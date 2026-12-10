package com.example.product.tcc;

import com.example.common.model.Result;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/stock/tcc")
@RequiredArgsConstructor
public class StockTccController {

    private final StockTccAction stockTccAction;

    @PostMapping("/try")
    public Result<Boolean> tryDeduct(@RequestParam("productId") Long productId,
        @RequestParam("quantity") Integer quantity) {

        // Seata的TCC代理会自动拦截此调用，自动创建BusinessActionContext
        boolean success = stockTccAction.tryDeduct(null, productId, quantity);
        return Result.success(success);
    }
}
