package com.example.order.sentinel.order;

import com.alibaba.csp.sentinel.init.InitFunc;
import com.alibaba.csp.sentinel.spi.Spi;

@Spi(order = 1)
public class FirstInit implements InitFunc {
    @Override
    public void init() throws Exception {
        System.out.println("[SPI] FirstInit 执行");
    }
}
