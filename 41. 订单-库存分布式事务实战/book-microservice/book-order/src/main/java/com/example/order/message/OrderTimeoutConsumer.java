package com.example.order.message;

import com.example.order.mapper.OrderMapper;
import com.example.order.model.Order;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.apache.rocketmq.spring.annotation.RocketMQMessageListener;
import org.apache.rocketmq.spring.core.RocketMQListener;
import org.springframework.stereotype.Component;

@Slf4j
@Component
@RequiredArgsConstructor
@RocketMQMessageListener(
        topic = "order-timeout-topic",
        consumerGroup = "book-order-timeout-consumer-group"
)
public class OrderTimeoutConsumer implements RocketMQListener<String> {

    private final OrderMapper orderMapper;
    private final OrderTimeoutService orderTimeoutService;

    @Override
    public void onMessage(String message) {
        Long orderId;
        try {
            orderId = Long.parseLong(message);
        } catch (NumberFormatException e) {
            log.warn("[超时消费者] 消息格式异常：{}", message);
            return;
        }

        log.info("[超时消费者] 收到订单超时消息：orderId={}", orderId);

        // 1. 查询订单当前状态
        Order order = orderMapper.selectById(orderId);
        if (order == null) {
            log.warn("[超时消费者] 订单不存在：orderId={}", orderId);
            return;
        }

        // 2. 只有状态为CREATED的订单才能取消
        if(!"CREATED".equals(order.getStatus())) {
            log.info("[超时消费者] 订单状态为{}，无需取消：orderId={}", order.getStatus(), orderId);
            return;
        }

        // 3. 执行取消
        orderTimeoutService.cancelTimeoutOrder(orderId);
    }
}
