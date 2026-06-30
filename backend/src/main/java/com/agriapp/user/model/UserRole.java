package com.agriapp.user.model;

import java.util.Arrays;

/**
 * 用户角色枚举
 */
public enum UserRole {
    FARMER("farmer"),
    EXPERT("expert"),
    ENTERPRISE("enterprise"),
    ADMIN("admin"),
    SUPER_ADMIN("super_admin");

    private final String value;

    UserRole(String value) {
        this.value = value;
    }

    public String getValue() {
        return value;
    }

    /**
     * 根据数据库存储值获取枚举，不区分大小写
     */
    public static UserRole fromValue(String value) {
        if (value == null || value.isBlank()) {
            throw new IllegalArgumentException("UserRole value cannot be null or empty");
        }
        return Arrays.stream(values())
                .filter(role -> role.value.equalsIgnoreCase(value.trim()))
                .findFirst()
                .orElseThrow(() -> new IllegalArgumentException("Unknown UserRole value: " + value));
    }

    /**
     * 是否为管理员角色（包含 ADMIN 和 SUPER_ADMIN）
     */
    public boolean isAdmin() {
        return this == ADMIN || this == SUPER_ADMIN;
    }

    /**
     * 是否为超级管理员
     */
    public boolean isSuperAdmin() {
        return this == SUPER_ADMIN;
    }
}