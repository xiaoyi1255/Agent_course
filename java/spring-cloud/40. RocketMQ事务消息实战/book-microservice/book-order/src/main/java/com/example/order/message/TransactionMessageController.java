package com.example.order.message;

import com.example.common.model.Result;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/tx")
@RequiredArgsConstructor
public class TransactionMessageController {

    private final OrderTransactionProducer producer;

    @PostMapping("/order/{orderId}")
    public Result<String> createOrderWithTx(@PathVariable("orderId") Long orderId) {
        producer.sendOrderTransactionMessage(orderId);
        return Result.success("事务消息已发送，orderId=" + orderId);
    }
}