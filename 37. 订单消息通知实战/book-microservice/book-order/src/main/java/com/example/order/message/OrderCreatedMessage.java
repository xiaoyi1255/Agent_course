package com.example.order.message;

import lombok.Data;

import java.io.Serializable;
import java.util.List;

@Data
public class OrderCreatedMessage implements Serializable {
    private Long orderId;
    private Long userId;
    private List<OrderItemMessage> items;
    private Double totalAmount;

    @Data
    public static class OrderItemMessage {
        private Long productId;
        private Integer quantity;
    }
}