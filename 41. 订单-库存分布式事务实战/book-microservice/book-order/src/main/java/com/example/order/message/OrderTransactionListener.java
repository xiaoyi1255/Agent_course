package com.example.order.message;

import com.example.order.mapper.OrderMapper;
import com.example.order.model.Order;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.apache.rocketmq.spring.annotation.RocketMQTransactionListener;
import org.apache.rocketmq.spring.core.RocketMQLocalTransactionListener;
import org.apache.rocketmq.spring.core.RocketMQLocalTransactionState;
import org.springframework.messaging.Message;
import org.springframework.stereotype.Component;


@Slf4j
@Component
@RequiredArgsConstructor
@RocketMQTransactionListener
public class OrderTransactionListener implements RocketMQLocalTransactionListener {

    private final OrderMapper orderMapper;

    @Override
    public RocketMQLocalTransactionState executeLocalTransaction(Message message, Object o) {
        Long orderId = Long.valueOf(o.toString());

        // 数据库中已经通过createOrder方法保存订单，查询订单是否存在
        Order order = orderMapper.selectById(orderId);
        if (order != null) {
            log.info("[事务消息] 订单存在，返回COMMIT：orderId={}", orderId);
            return RocketMQLocalTransactionState.COMMIT;
        }

        log.info("[事务消息] 订单不存在，返回ROLLBACK：orderId={}", orderId);
        return RocketMQLocalTransactionState.ROLLBACK;
    }

    @Override
    public RocketMQLocalTransactionState checkLocalTransaction(Message message) {
        // 从消息体中提取orderId
        Long orderId = Long.valueOf(new String((byte[])message.getPayload()));
        Order order = orderMapper.selectById(orderId);
        return order != null
                ? RocketMQLocalTransactionState.COMMIT
                : RocketMQLocalTransactionState.ROLLBACK;
    }
}
