package com.example.order.message;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.apache.rocketmq.client.producer.SendResult;
import org.apache.rocketmq.client.producer.SendStatus;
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

    //发送延迟消息
    public void sendOrderTimeoutDelayMessage(Long orderId) {
        String messageBody = String.valueOf(orderId);

        // 消息定义：Message对象使用Spring框架内置的组件
        Message<String> message = MessageBuilder.withPayload(messageBody)
                .setHeader(RocketMQHeaders.KEYS, "order_timeout_" + orderId)
                .build();

        // 5.X 版本使用这种方式来发送延迟消息
        SendResult result = rocketMQTemplate.syncSend("order-timeout-topic", message, 3000, 4);

        if(result.getSendStatus() != SendStatus.SEND_OK){
            log.error("[延迟消息] 发送失败：orderId={}, status={}", orderId, result.getSendStatus());
            throw new RuntimeException("订单超市延迟消息发送失败");
        }

        log.info("[延迟消息] 已发送：orderId={}, delayLevel={}, msgId={}",
                orderId, ORDER_TIMEOUT_DELAY_LEVEL, result.getMsgId());
    }
}
