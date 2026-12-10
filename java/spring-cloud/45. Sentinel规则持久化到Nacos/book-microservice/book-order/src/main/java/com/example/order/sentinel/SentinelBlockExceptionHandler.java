package com.example.order.sentinel;

import com.alibaba.csp.sentinel.adapter.spring.webmvc_v6x.callback.BlockExceptionHandler;
import com.alibaba.csp.sentinel.slots.block.BlockException;
import com.alibaba.csp.sentinel.slots.block.degrade.DegradeException;
import com.alibaba.csp.sentinel.slots.block.flow.FlowException;
import com.alibaba.csp.sentinel.slots.block.flow.param.ParamFlowException;
import com.alibaba.csp.sentinel.slots.system.SystemBlockException;
import com.example.common.enums.ResultCode;
import com.example.common.exception.ResourceNotFoundException;
import com.example.common.model.Result;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;

import java.nio.charset.StandardCharsets;


@Component
@RequiredArgsConstructor
@Slf4j
public class SentinelBlockExceptionHandler implements BlockExceptionHandler {

    private final ObjectMapper objectMapper = new ObjectMapper();

    @Override
    public void handle(HttpServletRequest request, HttpServletResponse response, String s, BlockException e) throws Exception {

        // 抛出429状态码：Too Many Requests
        response.setStatus(429);
        response.setContentType(MediaType.APPLICATION_JSON_VALUE);
        response.setCharacterEncoding(StandardCharsets.UTF_8.name());

        Result<Void> body;
        if (e instanceof FlowException) {
            body = Result.error(429, "请求过于频繁，请稍后重试");
        } else if (e instanceof DegradeException) {
            body = Result.error(503, "服务暂时不可用，请稍后重试");
        } else if(e instanceof ParamFlowException) {
            body = Result.error(429, "热点参数访问过于频繁");
        } else if (e instanceof SystemBlockException) {
            body = Result.error(503, "系统负载过高，请稍后重试");
        } else {
            body = Result.error(ResultCode.INTERNAL_ERROR);
        }

        log.warn("[Sentinel] 请求被拦截：path={}, reason={}", request.getRequestURI(), e.getClass().getSimpleName());
        response.getWriter().write(objectMapper.writeValueAsString(body));
    }
}
