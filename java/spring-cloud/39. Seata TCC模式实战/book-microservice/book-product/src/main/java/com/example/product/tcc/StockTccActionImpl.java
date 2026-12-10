package com.example.product.tcc;

import com.example.product.mapper.ProductMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.apache.seata.rm.tcc.api.BusinessActionContext;
import org.apache.seata.rm.tcc.api.BusinessActionContextParameter;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

@Slf4j
@Component
@RequiredArgsConstructor
public class StockTccActionImpl implements StockTccAction {

    private final ProductMapper productMapper;

    @Override
    @Transactional(rollbackFor = Exception.class)
    public boolean tryDeduct(BusinessActionContext context,
            @BusinessActionContextParameter(paramName = "productId") Long productId,
            @BusinessActionContextParameter(paramName = "quantity") Integer quantity) {

        // 冻结库存数量，条件更新，只有在可用库存充足时进行冻结
        int rows = productMapper.freezeStock(productId, quantity);
        if(rows == 0) {
            throw new RuntimeException("库存不足，无法冻结：productId=" + productId);
        }

        log.info("[TCC-Try] 库存冻结成功：productId=" + productId + ", quantity=" + quantity
            + ", xid=" + context.getXid());
        return true;
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public boolean confirm(BusinessActionContext context) {
        Object productObj = context.getActionContext("productId");
        Object quantityObj = context.getActionContext("quantity");

        if(productObj == null || quantityObj == null) {
            log.warn("[TCC-Confirm] 参数为空，抛出异常，xid=" + context.getXid());
            throw new RuntimeException("[TCC-Confirm] 参数为空，直接返回，xid=" + context.getXid());
        }

        Long productId = Long.valueOf(productObj.toString());
        Integer quantity = Integer.valueOf(quantityObj.toString());

        // 冻结库存转为实际扣减
        int rows = productMapper.confirmDeduct(productId, quantity);
        log.info("[TCC-Confirm] 库存扣减完成：productId=" + productId + ", quantity=" + quantity
                + ", xid=" + context.getXid());
        return true;
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public boolean cancel(BusinessActionContext context) {
        Object productObj = context.getActionContext("productId");
        Object quantityObj = context.getActionContext("quantity");

        // 空回滚：Try未成功执行，参数不存在，直接返回成功
        if(productObj == null || quantityObj == null) {
            log.warn("[TCC-Cancel] 参数为空，判定为空回滚，直接返回成功，xid=" + context.getXid());
            return true;
        }

        Long productId = Long.valueOf(productObj.toString());
        Integer quantity = Integer.valueOf(quantityObj.toString());

        // 释放冻结库存
        int rows = productMapper.releaseFrozenStock(productId, quantity);
        log.info("[TCC-Cancel] 库存冻结已释放：productId=" + productId + ", quantity=" + quantity
                + ", xid=" + context.getXid());

        return true;
    }
}
