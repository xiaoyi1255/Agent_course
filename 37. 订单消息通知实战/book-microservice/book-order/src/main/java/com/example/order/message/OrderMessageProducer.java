package com.example.order.message;

import com.alibaba.fastjson.JSON;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.apache.rocketmq.client.producer.SendCallback;
import org.apache.rocketmq.client.producer.SendResult;
import org.apache.rocketmq.client.producer.SendStatus;
import org.apache.rocketmq.common.message.MessageConst;
import org.apache.rocketmq.spring.core.RocketMQTemplate;
import org.apache.rocketmq.spring.support.RocketMQHeaders;
import org.springframework.messaging.Message;
import org.springframework.messaging.support.MessageBuilder;
import org.springframework.stereotype.Service;

@Slf4j
@Service
@RequiredArgsConstructor
public class OrderMessageProducer {

    private final RocketMQTemplate rocketMQTemplate;

    private static final String TOPIC_TAG = "order-topic:created";

    // 订单超时延迟等级：14级=10分钟
    private static final int ORDER_TIMEOUT_DELAY_LEVEL = 2;

    public void sendOrderCreatedReliably(Long orderId, OrderCreatedMessage message) {
        String json = JSON.toJSONString(message);

        try {
            SendResult result = rocketMQTemplate.syncSend("order-topic-reliably:created", json);
            if(result.getSendStatus() != SendStatus.SEND_OK) {
                saveFailure("order-topic-reliably", json, result.getSendStatus().name());
            }
        } catch (Exception e) {
            log.error("[订单消息] 发送异常，落库待重试", e);
            saveFailure("order-topic-reliably", json, "Exception");
        }
    }

    private void saveFailure(String topic, String json, String name) {
        // 正式环境中报错信息需要保存到数据库，后续定时任务补发
        log.info("[订单消息] 发送失败。Topic={}, 消息内容={}， 发送状态：{}", topic, json, name);
    }

    public void sendOrderMessageWithTag(Long orderId, String tag) {
        String message = "orderId=" + orderId + ",tag=" + tag;
        rocketMQTemplate.syncSend("order-topic:" + tag, message);
        log.info("[消息发送] orderId={}, tag={}", orderId, tag);
    }

    public void sendOrderMessageWithAmount(Long orderId, Double amount, String region) {
        Message<String> message = MessageBuilder.withPayload("orderId=" + orderId)
                .setHeader("amount", amount) // 用户属性：金额
                .setHeader("region", region) // 用户属性：地区
                .build();

        rocketMQTemplate.syncSend("order-topic:", message);
        log.info("[消息发送] orderId={}, amount={}, region={}", orderId, amount, region);
    }

    //发送延迟消息
    public void sendOrderTimeoutDelayMessage(Long orderId) {
        String messageBody = String.valueOf(orderId);

        // 消息定义：Message对象使用Spring框架内置的组件
        Message<String> message = MessageBuilder.withPayload(messageBody)
                .setHeader(RocketMQHeaders.KEYS, "order_timeout_" + orderId)
                // 消息头中设置延迟级别：5.X版本中不生效
                .setHeader(MessageConst.PROPERTY_DELAY_TIME_LEVEL, ORDER_TIMEOUT_DELAY_LEVEL)
                .build();

//        SendResult result = rocketMQTemplate.syncSend("order-timeout-topic", message);

        // 5.X 版本使用这种方式来发送延迟消息
        SendResult result = rocketMQTemplate.syncSend("order-timeout-topic", message, 3000, 4);

        if(result.getSendStatus() != SendStatus.SEND_OK){
            log.error("[延迟消息] 发送失败：orderId={}, status={}", orderId, result.getSendStatus());
            throw new RuntimeException("订单超市延迟消息发送失败");
        }

        log.info("[延迟消息] 已发送：orderId={}, delayLevel={}, msgId={}",
                orderId, ORDER_TIMEOUT_DELAY_LEVEL, result.getMsgId());
    }

    // 同步发送：可靠
    public void sendOrderCreatedSync(Long orderId) {
        String message = "订单已创建，orderId=" + orderId;
        SendResult result = rocketMQTemplate.syncSend(TOPIC_TAG, message);
        if(result.getSendStatus() != SendStatus.SEND_OK) {
            log.error("[同步发送] 失败：orderId={}, status={}", orderId, result.getSendStatus());
            throw new RuntimeException("订单消息发送失败：" + result.getSendStatus());
        }

        log.info("[同步发送] 成功: orderId={}, msgId={}", orderId, result.getMsgId());
    }

    // 异步发送：回调处理
    public void sendOrderCreatedAsync(Long orderId) {
        String message = "订单已创建，orderId=" + orderId;

        rocketMQTemplate.asyncSend(TOPIC_TAG, message, new SendCallback() {

            @Override
            public void onSuccess(SendResult sendResult) {
                log.info("[异步发送] 成功: orderId={}, msgId={}", orderId, sendResult.getMsgId());
            }

            @Override
            public void onException(Throwable throwable) {
                log.error("[异步发送] 失败，需要补偿：orderId={}", orderId, throwable);
                // 生产环境：写入本地失败表，由定时任务进行补偿发送
            }
        });
    }

    // 单向发送：不可靠
    public void sendAccessLog(Long orderId) {
        String message = "订单已创建，orderId=" + orderId;

        rocketMQTemplate.sendOneWay("log-topic:access", message);
        // 不检查结果
    }
}
