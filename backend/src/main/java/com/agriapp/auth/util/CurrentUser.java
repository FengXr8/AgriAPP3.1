package com.agriapp.auth.util;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Component;

/**
 * 当前用户上下文工具类
 * 使用 ThreadLocal 存储当前请求的用户信息，供业务层获取
 * 仅在认证启用时加载（agri.auth.enabled=true）
 */
@Component
@ConditionalOnProperty(name = "agri.auth.enabled", havingValue = "true")
public class CurrentUser {

    private static final ThreadLocal<UserContext> CONTEXT = new ThreadLocal<>();

    /**
     * 用户上下文内部类
     */
    public static class UserContext {
        private String userId;
        private String phone;
        private String role;

        public UserContext() {
        }

        public UserContext(String userId, String phone, String role) {
            this.userId = userId;
            this.phone = phone;
            this.role = role;
        }

        public String getUserId() {
            return userId;
        }

        public void setUserId(String userId) {
            this.userId = userId;
        }

        public String getPhone() {
            return phone;
        }

        public void setPhone(String phone) {
            this.phone = phone;
        }

        public String getRole() {
            return role;
        }

        public void setRole(String role) {
            this.role = role;
        }
    }

    /**
     * 设置当前用户上下文
     * @param userId 用户ID
     * @param phone 手机号
     * @param role 角色
     */
    public void set(String userId, String phone, String role) {
        CONTEXT.set(new UserContext(userId, phone, role));
    }

    /**
     * 设置当前用户上下文对象
     * @param context 上下文对象
     */
    public void set(UserContext context) {
        CONTEXT.set(context);
    }

    /**
     * 获取当前用户上下文
     * @return 用户上下文对象，可能为 null
     */
    public UserContext get() {
        return CONTEXT.get();
    }

    /**
     * 获取当前用户ID
     * @return 用户ID，无则返回 null
     */
    public String getUserId() {
        UserContext context = CONTEXT.get();
        return context != null ? context.getUserId() : null;
    }

    /**
     * 获取当前手机号
     * @return 手机号，无则返回 null
     */
    public String getPhone() {
        UserContext context = CONTEXT.get();
        return context != null ? context.getPhone() : null;
    }

    /**
     * 获取当前角色
     * @return 角色，无则返回 null
     */
    public String getRole() {
        UserContext context = CONTEXT.get();
        return context != null ? context.getRole() : null;
    }

    /**
     * 清理当前线程上下文
     */
    public void clear() {
        CONTEXT.remove();
    }
}
