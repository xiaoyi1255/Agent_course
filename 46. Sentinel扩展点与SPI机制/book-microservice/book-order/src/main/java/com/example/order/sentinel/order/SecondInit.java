package com.example.order.sentinel.order;

import com.alibaba.csp.sentinel.init.InitFunc;
import com.alibaba.csp.sentinel.spi.Spi;

@Spi(order = 2)
public class SecondInit implements InitFunc {
    @Override
    public void init() throws Exception {
        System.out.println("[SPI] SecondInit 执行");
    }
}
