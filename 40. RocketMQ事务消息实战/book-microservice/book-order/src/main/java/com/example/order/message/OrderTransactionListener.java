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
        log.info("[事务消息] 执行本地事务：orderId={}", orderId);

        try {
            // 本地事务：写入订单（采用模拟数据进行简化，实际场景需要包含完整的订单创建逻辑）
            Order order = new Order();
            order.setId(orderId);
            order.setOrderNumber("order-" + orderId);
            order.setUserId(1L);
            order.setTotalAmount(100.0);
            order.setStatus("CREATED");
            orderMapper.insert(order);

            log.info("[事务消息] 本地事务执行成功，返回COMMIT：orderId={}", orderId);
            return RocketMQLocalTransactionState.UNKNOWN;
        } catch (Exception e) {
            log.error("[事务消息] 本地事务执行失败，返回ROLLBACK：orderId={}", orderId, e);
            return RocketMQLocalTransactionState.ROLLBACK;
        }

    }

    @Override
    public RocketMQLocalTransactionState checkLocalTransaction(Message message) {
        // 从消息体中提取orderId
        Long orderId = Long.valueOf(new String((byte[])message.getPayload()));
        log.info("[事务消息] 回查本地事务：orderId={}", orderId);

        Order order = orderMapper.selectById(orderId);
        if(order != null) {
            log.info("[事务消息] 回查结果：订单存在，返回COMMIT：orderId={}", orderId);
            return RocketMQLocalTransactionState.COMMIT;
        } else {
            log.info("[事务消息] 回查结果：订单不存在，返回ROLLBACK：orderId={}", orderId);
            return RocketMQLocalTransactionState.ROLLBACK;
        }
    }
}
