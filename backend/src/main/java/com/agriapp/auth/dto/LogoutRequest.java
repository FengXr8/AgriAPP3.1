package com.agriapp.auth.dto;

import jakarta.validation.constraints.NotBlank;

/**
 * 登出请求 DTO
 */
public class LogoutRequest {

    @NotBlank(message = "refreshToken不能为空")
    private String refreshToken;

    public LogoutRequest() {
    }

    public LogoutRequest(String refreshToken) {
        this.refreshToken = refreshToken;
    }

    public String getRefreshToken() {
        return refreshToken;
    }

    public void setRefreshToken(String refreshToken) {
        this.refreshToken = refreshToken;
    }
}