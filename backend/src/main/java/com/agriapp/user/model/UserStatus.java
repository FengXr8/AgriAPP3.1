package com.agriapp.user.model;

import java.util.Arrays;

/**
 * 用户状态枚举
 */
public enum UserStatus {
    ACTIVE("active"),
    PENDING("pending"),
    DISABLED("disabled"),
    LOCKED("locked"),
    DELETED("deleted");

    private final String value;

    UserStatus(String value) {
        this.value = value;
    }

    public String getValue() {
        return value;
    }

    /**
     * 根据数据库存储值获取枚举，不区分大小写
     */
    public static UserStatus fromValue(String value) {
        if (value == null || value.isBlank()) {
            throw new IllegalArgumentException("UserStatus value cannot be null or empty");
        }
        return Arrays.stream(values())
                .filter(status -> status.value.equalsIgnoreCase(value.trim()))
                .findFirst()
                .orElseThrow(() -> new IllegalArgumentException("Unknown UserStatus value: " + value));
    }

    /**
     * 当前状态是否允许登录
     */
    public boolean canLogin() {
        return this == ACTIVE;
    }
}