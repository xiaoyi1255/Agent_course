package com.example.order.message;

import com.alibaba.fastjson.JSONException;
import com.alibaba.fastjson2.JSON;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.example.common.exception.BusinessException;
import com.example.common.feign.dto.StockDeductRequest;
import com.example.common.model.Result;
import com.example.order.client.BookClient;
import com.example.order.mapper.ItemMapper;
import com.example.order.mapper.MqConsumeRecordMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.apache.rocketmq.spring.annotation.RocketMQMessageListener;
import org.apache.rocketmq.spring.core.RocketMQListener;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Component;

@Slf4j
@Component
@RequiredArgsConstructor
@RocketMQMessageListener(
        topic = "order-topic-reliably",
        selectorExpression = "created",
        consumerGroup = "book-order-stock-consumer-group"
)
public class OrderStockConsumer implements RocketMQListener<String> {

    private final MqConsumeRecordMapper consumeRecordMapper;

    private final BookClient bookClient;

    private final OrderTimeoutService orderTimeoutService;

    private static final String CONSUMER_GROUP = "book-order-stock-consumer-group";
    private static final String TOPIC = "order-topic-reliably";
    private final ItemMapper itemMapper;

    @Override
    public void onMessage(String message) {

        OrderCreatedMessage msg;
        try {
            msg = JSON.parseObject(message, OrderCreatedMessage.class);
        } catch (JSONException e) {
            log.error("[库存消费者] 订单消息不合法：message={}", message);
            throw new RuntimeException(e);
        }

        Long orderId = msg.getOrderId();
        String bizKey = String.valueOf(orderId);

        // 1. 幂等检查
        if(!tryAcquireIdempotent(bizKey)) {
            log.info("[库存消费者] 消息已处理过，所以跳过，orderId={}", orderId);
            return;
        }

        // 2. 逐项扣减库存
        try {
            for(OrderCreatedMessage.OrderItemMessage item : msg.getItems()) {
                // 调用图书服务扣减库存（写操作，失败抛出异常从而触发本地事务的回滚）
                StockDeductRequest stockDeductRequest = new StockDeductRequest();
                stockDeductRequest.setProductId(item.getProductId());
                stockDeductRequest.setQuantity(item.getQuantity());

                Result<Void> stockResult = bookClient.deductStock(stockDeductRequest);
                if(stockResult == null || stockResult.getCode() != 200) {
                    String errorMsg = stockResult != null ? stockResult.getMessage() : "未知错误";
                    throw new BusinessException("扣减库存失败，productId=" + item.getProductId() + "," + errorMsg);
                }

                log.info("[库存消费者] 扣减成功：orderId={}, productId={}, quantity={}",
                        orderId, item.getProductId(), item.getQuantity());
            }

            updateIdempotentStatus(bizKey, "SUCCESS");
            log.info("[库存消费者] 订单库存扣减完成：orderId={}", orderId);
        } catch (Exception e) {
            if(e.getMessage().contains("库存不足")) {
                // 业务性失败，不需要重试，直接取消订单
                log.warn("[库存消费者] 库存扣减失败，取消订单，orderId={}", orderId);
                orderTimeoutService.cancelOrder(orderId, "库存不足");
                updateIdempotentStatus(bizKey, "SUCCESS"); // 标记为已处理，不再重试
            } else {
                updateIdempotentStatus(bizKey, "FAILED");
                log.error("[库存消费者] 订单扣减库存失败，触发重试：orderId={}", orderId, e);

                // 抛出异常，触发重试
                throw new RuntimeException("扣减库存失败", e);
            }
        }

    }

    private void updateIdempotentStatus(String bizKey, String status) {
        LambdaQueryWrapper<MqConsumeRecord> queryWrapper = new LambdaQueryWrapper<>();
        queryWrapper.eq(MqConsumeRecord::getConsumerGroup, CONSUMER_GROUP)
                .eq(MqConsumeRecord::getBizKey, bizKey);
        MqConsumeRecord update = new MqConsumeRecord();
        update.setStatus(status);
        consumeRecordMapper.update(update, queryWrapper);
    }

    private boolean tryAcquireIdempotent(String bizKey) {
        // 1. 先查是否已有记录
        LambdaQueryWrapper<MqConsumeRecord> queryWrapper = new LambdaQueryWrapper<>();
        queryWrapper.eq(MqConsumeRecord::getBizKey, bizKey)
                .eq(MqConsumeRecord::getConsumerGroup, CONSUMER_GROUP);
        MqConsumeRecord existing = consumeRecordMapper.selectOne(queryWrapper);

        if(existing != null) {
            if("SUCCESS".equals(existing.getStatus())) {
                // 已成功处理过，直接跳过
                return false;
            }

            if("FAILED".equals(existing.getStatus())) {
                // 上次处理失败，本次重试：把状态改回为 PROCESSING，允许继续处理
                MqConsumeRecord updateRecord = new MqConsumeRecord();
                updateRecord.setId(existing.getId());
                updateRecord.setStatus("PROCESSING");
                consumeRecordMapper.updateById(updateRecord);
                return true;
            }

            // 当前是PROCESSING状态：保险起见跳过，避免重复并发执行
            return false;
        }

        // 2. 无记录：插入PROCESSING状态的记录，靠唯一约束来防止并发性
        MqConsumeRecord consumeRecord = new MqConsumeRecord();
        consumeRecord.setConsumerGroup(CONSUMER_GROUP);
        consumeRecord.setBizKey(bizKey);
        consumeRecord.setTopic(TOPIC);
        consumeRecord.setStatus("PROCESSING");
        try {
            consumeRecordMapper.insert(consumeRecord);
            return true;
        } catch (DuplicateKeyException e) {
            // 并发场景：另一个实例已插入，说明正在处理或者已处理
            log.info("[消费者] 并发重复消息，跳过：bizKey={}", bizKey);
            return false;
        }
    }
}
