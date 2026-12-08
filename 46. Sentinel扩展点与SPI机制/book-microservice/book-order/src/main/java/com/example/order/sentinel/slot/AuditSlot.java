package com.example.order.sentinel.slot;

import com.alibaba.csp.sentinel.context.Context;
import com.alibaba.csp.sentinel.slotchain.AbstractLinkedProcessorSlot;
import com.alibaba.csp.sentinel.slotchain.ResourceWrapper;

public class AuditSlot extends AbstractLinkedProcessorSlot<Object> {
    @Override
    public void entry(Context context, ResourceWrapper resourceWrapper,
                      Object param, int count, boolean prioritized, Object... args) throws Throwable {
        System.out.println("[AuditSlot] 资源访问: " + resourceWrapper.getName());
        fireEntry(context, resourceWrapper, param, count, prioritized, args);
    }

    @Override
    public void exit(Context context, ResourceWrapper resourceWrapper,
                     int count, Object... args) {
        fireExit(context, resourceWrapper, count, args);
    }
}