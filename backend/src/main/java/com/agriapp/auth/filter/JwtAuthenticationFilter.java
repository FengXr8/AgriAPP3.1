package com.agriapp.auth.filter;

import com.agriapp.auth.util.CurrentUser;
import com.agriapp.auth.util.JwtUtils;
import jakarta.servlet.Filter;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.ServletRequest;
import jakarta.servlet.ServletResponse;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Component;

import java.io.IOException;

/**
 * JWT 认证过滤器
 * 拦截请求并验证 JWT Token，验证通过后放行
 * 通过 agri.auth.enabled 配置控制是否启用，默认不启用
 */
@Component
@ConditionalOnProperty(name = "agri.auth.enabled", havingValue = "true")
public class JwtAuthenticationFilter implements Filter {

    private final JwtUtils jwtUtils;
    private final CurrentUser currentUser;

    public JwtAuthenticationFilter(JwtUtils jwtUtils, CurrentUser currentUser) {
        this.jwtUtils = jwtUtils;
        this.currentUser = currentUser;
    }

    @Override
    public void doFilter(ServletRequest request, ServletResponse response, FilterChain chain)
            throws IOException, ServletException {

        HttpServletRequest httpRequest = (HttpServletRequest) request;
        HttpServletResponse httpResponse = (HttpServletResponse) response;

        httpResponse.setHeader("Access-Control-Allow-Origin", "*");
        httpResponse.setHeader("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, PATCH, OPTIONS");
        httpResponse.setHeader("Access-Control-Allow-Headers", "*");
        httpResponse.setHeader("Access-Control-Max-Age", "3600");

        if ("OPTIONS".equalsIgnoreCase(httpRequest.getMethod())) {
            httpResponse.setStatus(HttpServletResponse.SC_OK);
            return;
        }

        String path = httpRequest.getRequestURI();

        if (isWhitelisted(path)) {
            chain.doFilter(request, response);
            return;
        }

        String authHeader = httpRequest.getHeader("Authorization");

        if (authHeader == null || !authHeader.startsWith("Bearer ")) {
            httpResponse.setStatus(HttpServletResponse.SC_UNAUTHORIZED);
            httpResponse.setContentType("application/json;charset=UTF-8");
            httpResponse.getWriter().write(
                    "{\"code\":401,\"message\":\"UNAUTHORIZED\",\"data\":null}"
            );
            return;
        }

        String token = authHeader.substring(7);

        if (!jwtUtils.validateToken(token)) {
            httpResponse.setStatus(HttpServletResponse.SC_UNAUTHORIZED);
            httpResponse.setContentType("application/json;charset=UTF-8");
            httpResponse.getWriter().write(
                    "{\"code\":401,\"message\":\"INVALID_TOKEN\",\"data\":null}"
            );
            return;
        }

        String userId = jwtUtils.extractUserId(token);
        String phone = jwtUtils.extractPhone(token);
        String role = jwtUtils.extractRole(token);

        try {
            currentUser.set(userId, phone, role);
            chain.doFilter(request, response);
        } finally {
            currentUser.clear();
        }
    }

    private boolean isWhitelisted(String path) {
        return path.startsWith("/api/auth/");
    }
}
