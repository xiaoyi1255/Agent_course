package com.example.order.sentinel;

import com.alibaba.csp.sentinel.annotation.SentinelResource;
import com.alibaba.csp.sentinel.slots.block.BlockException;
import com.example.common.exception.BusinessException;
import com.example.common.exception.ResourceNotFoundException;
import com.example.common.feign.dto.ProductDto;
import com.example.common.model.Result;
import com.example.order.client.BookClient;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
@Slf4j
public class ProductQueryService {

    private final BookClient bookClient;
    private final ProductLocalCache productLocalCache;

    @SentinelResource(
            value = "getProductById",
            blockHandler = "getProductBlockHandler",
            fallback = "getProductFallback"
    )
    public ProductDto getProductById(Long productId) {
        Result<ProductDto> result = bookClient.findProductById(productId);

        if(result == null || result.getData() == null) {
            throw new ResourceNotFoundException("图书", productId);
        }

        ProductDto productDto = result.getData();

        // 成功后写入本地缓存，作为兜底方案
        productLocalCache.put(productId, productDto);
        return productDto;
    }

    // 降级处理：限流/熔断触发时调用
    // 返回本地缓存中的数据，缓存如果不存在则返回兜底提示语
    public ProductDto getProductBlockHandler(Long productId, BlockException ex) {
        log.warn("[降级] 服务调用被熔断/限流：productId={}, reason={}", productId,
                ex.getClass().getSimpleName());

        ProductDto cached = productLocalCache.get(productId);
        if(cached != null) {
            return cached; // 返回缓存数据
        }

        ProductDto result = new ProductDto();
        result.setId(-100L);
        return result;
    }

    // Fallback：业务异常时执行（比方说商品信息不存在）
    public ProductDto getProductFallback(Long productId, Throwable ex) {
        log.warn("[fallback] 业务异常：productId={}, error={}", productId, ex.getMessage());
        throw new BusinessException("查询图书失败：" + ex.getMessage());
    }
}
