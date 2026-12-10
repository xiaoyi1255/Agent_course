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
}
