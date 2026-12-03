package com.example.product.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.example.product.model.Product;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Update;

@Mapper
public interface ProductMapper extends BaseMapper<Product> {

    /**
     * 扣减库存：使用条件更新防止超卖
     * 只有 stock >= quantity 时才会更新成功
     */
    @Update("UPDATE product SET stock = stock - #{quantity}, " +
            "sales = sales + #{quantity} " +
            "WHERE id = #{productId} AND stock >= #{quantity}")
    int deductStock(@Param("productId") Long productId,
                    @Param("quantity") Integer quantity);


    /** Try：冻结库存（可用库存 = stock - frozen_stock） */
    @Update("UPDATE product SET frozen_stock = frozen_stock + #{quantity} " +
            "WHERE id = #{productId} AND stock - frozen_stock >= #{quantity}")
    int freezeStock(@Param("productId") Long productId, @Param("quantity") Integer quantity);

    /** Confirm：实际扣减（stock减少，frozen_stock减少） */
    @Update("UPDATE product SET stock = stock - #{quantity}, " +
            "frozen_stock = frozen_stock - #{quantity}, " +
            "sales = sales + #{quantity} " +
            "WHERE id = #{productId} AND frozen_stock >= #{quantity}")
    int confirmDeduct(@Param("productId") Long productId, @Param("quantity") Integer quantity);

    /** Cancel：释放冻结（frozen_stock减少，stock不变） */
    @Update("UPDATE product SET frozen_stock = frozen_stock - #{quantity} " +
            "WHERE id = #{productId} AND frozen_stock >= #{quantity}")
    int releaseFrozenStock(@Param("productId") Long productId, @Param("quantity") Integer quantity);
}