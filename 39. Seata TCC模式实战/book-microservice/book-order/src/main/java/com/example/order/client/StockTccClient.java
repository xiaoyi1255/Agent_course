package com.example.order.client;

import com.example.common.model.Result;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;

@FeignClient(name = "book-product", path = "/api/stock/tcc", contextId = "bookProductStockClient")
public interface StockTccClient {

    @PostMapping("/try")
    Result<Boolean> tryDeduct(@RequestParam("productId") Long productId,
                                     @RequestParam("quantity") Integer quantity);
}
