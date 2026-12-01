package com.example.order.message.filter;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.apache.rocketmq.spring.annotation.RocketMQMessageListener;
import org.apache.rocketmq.spring.core.RocketMQListener;
import org.springframework.stereotype.Component;

@Slf4j
@Component
@RocketMQMessageListener(
        topic = "order-topic",
        selectorExpression = "paid", // 只订阅支付成功的消息
        consumerGroup = "point-service-consumer-group"
)
public class PointServiceConsumer implements RocketMQListener<String> {
    @Override
    public void onMessage(String message) {
        // 发送积分数量
        log.info("[积分服务] 收到支付消息，准备发放积分：{}", message);
    }
}
