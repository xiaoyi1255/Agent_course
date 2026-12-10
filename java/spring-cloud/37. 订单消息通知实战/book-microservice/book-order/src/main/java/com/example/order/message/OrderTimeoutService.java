package com.example.order.message;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.example.order.mapper.OrderMapper;
import com.example.order.model.Order;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Slf4j
@Service
@RequiredArgsConstructor
public class OrderTimeoutService {

    private final OrderMapper orderMapper;

    @Transactional(rollbackFor = Exception.class)
    public void cancelTimeoutOrder(Long orderId) {

        LambdaUpdateWrapper<Order> update = new LambdaUpdateWrapper<Order>();
        update.eq(Order::getId, orderId)
                .eq(Order::getStatus, "CREATED")
                .set(Order::getStatus, "CANCELLED");

        int affected = orderMapper.update(null, update);
        if (affected > 0) {
            log.info("[超时订单] 订单已取消：orderId={}", orderId);
            // 执行业务逻辑
        } else {
            log.info("[超时订单] 订单状态已变更，取消未成功：orderId={}", orderId);
        }
    }

    @Transactional(rollbackFor = Exception.class)
    public void cancelOrder(Long orderId, String reason) {

        LambdaUpdateWrapper<Order> update = new LambdaUpdateWrapper<Order>();
        update.eq(Order::getId, orderId)
                .eq(Order::getStatus, "CREATED")
                .set(Order::getStatus, "CANCELLED");

        int affected = orderMapper.update(null, update);
        if (affected > 0) {
            log.info("[订单取消] 订单已取消：orderId={}，原因={}", orderId, reason);
            return;
        }

        // 影响行数为0：订单不存在，或者状态已经不是CREATED（已支付或已取消）
        Order order = orderMapper.selectById(orderId);
        if(order == null) {
            log.warn("[订单取消] 订单不存在：orderId={}", orderId);
        } else  {
            log.info("[订单取消] 订单状态为{}，取消未执行：orderId={}，原因={}",
                    order.getStatus(), orderId, reason);
        }

    }
}
