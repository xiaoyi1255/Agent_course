package com.example.order.message.filter;

import lombok.extern.slf4j.Slf4j;
import org.apache.rocketmq.spring.annotation.RocketMQMessageListener;
import org.apache.rocketmq.spring.annotation.SelectorType;
import org.apache.rocketmq.spring.core.RocketMQListener;
import org.springframework.stereotype.Component;

@Slf4j
@Component
@RocketMQMessageListener(
        topic = "order-topic",
        selectorExpression = "amount > 1000.0", // SQL92 表达式：超过1000元的为风控的消息
        selectorType = SelectorType.SQL92,
        consumerGroup = "risk-control-consumer-group"
)
public class RiskControlConsumer implements RocketMQListener<String> {
    @Override
    public void onMessage(String message) {
        // 风控逻辑
        log.info("[风控服务] 收到大额订单：{}", message);
    }
}