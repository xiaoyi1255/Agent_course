package com.example.order.sentinel;

import com.example.common.feign.dto.ProductDto;
import org.springframework.stereotype.Component;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Component
public class ProductLocalCache {
    private final Map<Long, ProductDto> cache = new ConcurrentHashMap<>();

    public void put(Long id, ProductDto productDto) {
        cache.put(id, productDto);
    }

    public ProductDto get(Long id) {
        return cache.get(id);
    }
}
