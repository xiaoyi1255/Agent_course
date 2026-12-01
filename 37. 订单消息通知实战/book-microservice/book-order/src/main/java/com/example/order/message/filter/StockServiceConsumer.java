package com.example.order.message.filter;

import lombok.extern.slf4j.Slf4j;
import org.apache.rocketmq.spring.annotation.RocketMQMessageListener;
import org.apache.rocketmq.spring.core.RocketMQListener;
import org.springframework.stereotype.Component;

@Slf4j
@Component
@RocketMQMessageListener(
        topic = "order-topic",
        selectorExpression = "created || cancelled", // 订阅创建和取消
        consumerGroup = "stock-service-consumer-group"
)
public class StockServiceConsumer implements RocketMQListener<String> {
    @Override
    public void onMessage(String message) {
        // 预占库存或者释放库存
        log.info("[库存服务] 收到库存相关消息：{}", message);
    }
}
