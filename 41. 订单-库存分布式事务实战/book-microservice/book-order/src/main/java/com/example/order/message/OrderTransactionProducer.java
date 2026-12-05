package com.example.order.message;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.apache.rocketmq.client.producer.TransactionSendResult;
import org.apache.rocketmq.spring.core.RocketMQTemplate;
import org.springframework.messaging.Message;
import org.springframework.messaging.support.MessageBuilder;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
@Slf4j
public class OrderTransactionProducer {

    private final RocketMQTemplate rocketMQTemplate;

    public void sendOrderTransactionMessage(Long orderId) {
        String destintion = "order-tx-topic:created";

        Message<String> message = MessageBuilder.withPayload(String.valueOf(orderId)).build();

        // 第三个参数会传给executeLocalTransaction方法
        TransactionSendResult result = rocketMQTemplate.sendMessageInTransaction(destintion, message, orderId);
        log.info("[事务消息] 发送结果：orderId={}， status={}", orderId, result.getLocalTransactionState());
    }
}
