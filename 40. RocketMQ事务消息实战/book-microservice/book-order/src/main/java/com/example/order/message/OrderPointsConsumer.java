package com.example.order.message;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.apache.rocketmq.spring.annotation.RocketMQMessageListener;
import org.apache.rocketmq.spring.core.RocketMQListener;
import org.springframework.stereotype.Component;
import org.springframework.stereotype.Service;

@Component
@RequiredArgsConstructor
@Slf4j
@RocketMQMessageListener(
        topic = "order-tx-topic",
        selectorExpression = "created",
        consumerGroup = "book-order-points-tx-consumer-group"
)
public class OrderPointsConsumer implements RocketMQListener<String> {

    @Override
    public void onMessage(String s) {
        Long orderId = Long.valueOf(s);
        log.info("[积分消费者] 收到订单消息，发放积分：orderId={}", orderId);
        // 实际应调用积分服务更新积分数量
    }
}
