package com.example.order.sentinel;


import com.alibaba.csp.sentinel.datasource.ReadableDataSource;
import com.alibaba.csp.sentinel.datasource.nacos.NacosDataSource;
import com.alibaba.csp.sentinel.init.InitFunc;
import com.alibaba.csp.sentinel.slots.block.degrade.DegradeRule;
import com.alibaba.csp.sentinel.slots.block.degrade.DegradeRuleManager;
import com.alibaba.fastjson.TypeReference;
import com.alibaba.fastjson.JSON;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Properties;

public class NacosDegradeDataSourceInit implements InitFunc {

    private static final String SERVER_ADDR = "127.0.0.1:8848";
    private static final String GROUP_ID = "SENTINEL_GROUP";
    private static final String DATA_ID = "book-order-degrade-rules";

    @Override
    public void init() throws Exception {

        Properties props = new Properties();
        props.put("serverAddr", SERVER_ADDR);
        props.put("namespace", "dev");

        // 创建Nacos数据源，解析JSON为降级规则列表：从Nacos中获取配置，然后转为规则对象加载到内存中
        ReadableDataSource<String, List<DegradeRule>> dataSource = new NacosDataSource<>(props, GROUP_ID, DATA_ID,
                source -> JSON.parseObject(source, new TypeReference<List<DegradeRule>>() {}));

        // 注册到DegradeRuleManager
        DegradeRuleManager.register2Property(dataSource.getProperty());

        System.out.println("[SPI InitFunc] Nacos降级数据源注册成功: " + DATA_ID);
    }
}
