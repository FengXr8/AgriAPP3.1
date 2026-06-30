package com.agriapp.auth.controller;

import com.agriapp.auth.dto.AuthResponse;
import com.agriapp.auth.dto.AuthUserDTO;
import com.agriapp.auth.dto.ChangePasswordRequest;
import com.agriapp.auth.dto.LoginRequest;
import com.agriapp.auth.dto.LogoutRequest;
import com.agriapp.auth.dto.RefreshTokenRequest;
import com.agriapp.auth.dto.RegisterRequest;
import com.agriapp.auth.model.RefreshToken;
import com.agriapp.auth.repository.RefreshTokenRepository;
import com.agriapp.auth.util.CurrentUser;
import com.agriapp.auth.util.JwtUtils;
import com.agriapp.common.ApiResponse;
import com.agriapp.user.model.User;
import com.agriapp.user.model.UserStatus;
import com.agriapp.user.service.UserService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.*;

import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.UUID;
import java.util.regex.Pattern;

/**
 * 认证控制器
 * 提供用户注册、登录等认证相关接口
 */
@RestController
@RequestMapping("/api/auth")
public class AuthController {

    private final UserService userService;
    private final JwtUtils jwtUtils;
    private final PasswordEncoder passwordEncoder;
    private final RefreshTokenRepository refreshTokenRepository;
    private final CurrentUser currentUser;
    private static final Pattern PHONE_PATTERN = Pattern.compile("^1[3-9]\\d{9}$");
    private static final DateTimeFormatter DATETIME_FORMAT = DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH:mm:ss'Z'");

    public AuthController(UserService userService, JwtUtils jwtUtils, PasswordEncoder passwordEncoder,
                          RefreshTokenRepository refreshTokenRepository, CurrentUser currentUser) {
        this.userService = userService;
        this.jwtUtils = jwtUtils;
        this.passwordEncoder = passwordEncoder;
        this.refreshTokenRepository = refreshTokenRepository;
        this.currentUser = currentUser;
    }

    /**
     * 用户注册
     * @param request 注册请求
     * @return 注册成功的用户信息
     */
    @PostMapping("/register")
    public ResponseEntity<ApiResponse<AuthUserDTO>> register(@RequestBody RegisterRequest request) {
        try {
            String phone = request.getPhone();
            String password = request.getPassword();
            String name = request.getName();

            if (phone == null || phone.isBlank()) {
                return ResponseEntity.badRequest()
                        .body(ApiResponse.error(400, "INVALID_PHONE_FORMAT"));
            }

            if (!PHONE_PATTERN.matcher(phone).matches()) {
                return ResponseEntity.badRequest()
                        .body(ApiResponse.error(400, "INVALID_PHONE_FORMAT"));
            }

            if (password == null || password.length() < 6) {
                return ResponseEntity.badRequest()
                        .body(ApiResponse.error(400, "PASSWORD_TOO_SHORT"));
            }

            if (name == null || name.isBlank()) {
                return ResponseEntity.badRequest()
                        .body(ApiResponse.error(400, "NAME_REQUIRED"));
            }

            if (userService.existsByPhone(phone)) {
                return ResponseEntity.status(HttpStatus.CONFLICT)
                        .body(ApiResponse.error(409, "PHONE_ALREADY_EXISTS"));
            }

            User user = userService.createUser(phone, password, name);
            AuthUserDTO userDTO = convertToAuthUserDTO(user);
            return ResponseEntity.ok(ApiResponse.success(userDTO));

        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(ApiResponse.error(500, "REGISTRATION_FAILED"));
        }
    }

    /**
     * 用户登录
     * @param request 登录请求
     * @return 认证响应（含 token 和用户信息）
     */
    @PostMapping("/login")
    public ResponseEntity<ApiResponse<AuthResponse>> login(@RequestBody LoginRequest request) {
        try {
            String phone = request.getPhone();
            String password = request.getPassword();

            if (phone == null || phone.isBlank() || password == null || password.isBlank()) {
                return ResponseEntity.badRequest()
                        .body(ApiResponse.error(400, "MISSING_PARAMETERS"));
            }

            User user;
            try {
                user = userService.getUserByPhone(phone);
            } catch (RuntimeException e) {
                return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                        .body(ApiResponse.error(401, "INVALID_CREDENTIALS"));
            }

            if (!passwordEncoder.matches(password, user.getPasswordHash())) {
                return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                        .body(ApiResponse.error(401, "INVALID_CREDENTIALS"));
            }

            UserStatus status = user.getStatus();
            if (status == UserStatus.DISABLED) {
                return ResponseEntity.status(HttpStatus.FORBIDDEN)
                        .body(ApiResponse.error(403, "ACCOUNT_DISABLED"));
            }
            if (status == UserStatus.LOCKED) {
                return ResponseEntity.status(HttpStatus.FORBIDDEN)
                        .body(ApiResponse.error(403, "ACCOUNT_LOCKED"));
            }
            if (status != UserStatus.ACTIVE) {
                return ResponseEntity.status(HttpStatus.FORBIDDEN)
                        .body(ApiResponse.error(403, "ACCOUNT_DISABLED"));
            }

            String roleValue = user.getRole() != null ? user.getRole().getValue() : "farmer";
            String accessToken = jwtUtils.generateAccessToken(user.getId(), phone, roleValue);
            String refreshToken = jwtUtils.generateRefreshToken(user.getId());

            // 保存 Refresh Token 到数据库
            try {
                String tokenHash = sha256Hash(refreshToken);
                RefreshToken tokenEntity = new RefreshToken();
                tokenEntity.setId(UUID.randomUUID().toString().replace("-", ""));
                tokenEntity.setUserId(user.getId());
                tokenEntity.setTokenHash(tokenHash);
                tokenEntity.setExpiresAt(LocalDateTime.now().plusSeconds(jwtUtils.getJwtProperties().getRefreshTokenExpireSeconds()));
                tokenEntity.setRevoked(false);
                tokenEntity.setCreatedAt(LocalDateTime.now());
                refreshTokenRepository.save(tokenEntity);
            } catch (Exception e) {
                return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                        .body(ApiResponse.error(500, "LOGIN_FAILED"));
            }

            AuthResponse authResponse = new AuthResponse();
            authResponse.setAccessToken(accessToken);
            authResponse.setRefreshToken(refreshToken);
            authResponse.setTokenType("Bearer");
            authResponse.setExpiresAt(jwtUtils.extractExpiration(accessToken).toInstant().toString());
            authResponse.setUser(convertToAuthUserDTO(user));

            return ResponseEntity.ok(ApiResponse.success(authResponse));

        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(ApiResponse.error(500, "LOGIN_FAILED"));
        }
    }

    /**
     * 刷新 Access Token
     * @param request 包含 refreshToken 的请求
     * @return 新的认证响应
     */
    @PostMapping("/refresh")
    public ResponseEntity<ApiResponse<AuthResponse>> refresh(@RequestBody RefreshTokenRequest request) {
        try {
            String refreshToken = request.getRefreshToken();
            if (refreshToken == null || refreshToken.isBlank()) {
                return ResponseEntity.badRequest()
                        .body(ApiResponse.error(400, "MISSING_PARAMETERS"));
            }

            // 计算 Token 哈希并查询数据库
            String tokenHash = sha256Hash(refreshToken);
            java.util.Optional<RefreshToken> tokenOpt = refreshTokenRepository.findByTokenHash(tokenHash);
            if (tokenOpt.isEmpty()) {
                return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                        .body(ApiResponse.error(401, "INVALID_REFRESH_TOKEN"));
            }

            RefreshToken storedToken = tokenOpt.get();

            // 检查是否已撤销
            if (storedToken.isRevoked()) {
                return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                        .body(ApiResponse.error(401, "TOKEN_REVOKED"));
            }

            // 检查是否过期
            if (storedToken.getExpiresAt().isBefore(LocalDateTime.now())) {
                return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                        .body(ApiResponse.error(401, "TOKEN_EXPIRED"));
            }

            // 获取用户信息
            User user = userService.getUserById(storedToken.getUserId());

            // 检查用户状态
            UserStatus status = user.getStatus();
            if (status != UserStatus.ACTIVE) {
                return ResponseEntity.status(HttpStatus.FORBIDDEN)
                        .body(ApiResponse.error(403, "ACCOUNT_DISABLED"));
            }

            // 生成新的 Access Token
            String roleValue = user.getRole() != null ? user.getRole().getValue() : "farmer";
            String newAccessToken = jwtUtils.generateAccessToken(user.getId(), user.getPhone(), roleValue);

            // 生成新的 Refresh Token 并替换旧 Token
            String newRefreshToken = jwtUtils.generateRefreshToken(user.getId());

            // 撤销旧 Token
            refreshTokenRepository.revoke(tokenHash);

            // 保存新 Token
            RefreshToken newTokenEntity = new RefreshToken();
            newTokenEntity.setId(UUID.randomUUID().toString().replace("-", ""));
            newTokenEntity.setUserId(user.getId());
            newTokenEntity.setTokenHash(sha256Hash(newRefreshToken));
            newTokenEntity.setExpiresAt(LocalDateTime.now().plusSeconds(jwtUtils.getJwtProperties().getRefreshTokenExpireSeconds()));
            newTokenEntity.setRevoked(false);
            newTokenEntity.setCreatedAt(LocalDateTime.now());
            refreshTokenRepository.save(newTokenEntity);

            // 构建响应
            AuthResponse authResponse = new AuthResponse();
            authResponse.setAccessToken(newAccessToken);
            authResponse.setRefreshToken(newRefreshToken);
            authResponse.setTokenType("Bearer");
            authResponse.setExpiresAt(jwtUtils.extractExpiration(newAccessToken).toInstant().toString());
            authResponse.setUser(convertToAuthUserDTO(user));

            return ResponseEntity.ok(ApiResponse.success(authResponse));

        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(ApiResponse.error(500, "REFRESH_FAILED"));
        }
    }

    /**
     * 用户登出
     * @param request 登出请求（包含 refreshToken，可选）
     * @return 成功响应
     */
    @PostMapping("/logout")
    public ResponseEntity<ApiResponse<Void>> logout(@RequestBody LogoutRequest request) {
        try {
            String refreshToken = request.getRefreshToken();

            if (refreshToken != null && !refreshToken.isBlank()) {
                // 模式一：携带 Token，撤销指定的 Refresh Token
                String tokenHash = sha256Hash(refreshToken);
                java.util.Optional<RefreshToken> tokenOpt = refreshTokenRepository.findByTokenHash(tokenHash);
                if (tokenOpt.isPresent()) {
                    refreshTokenRepository.revoke(tokenHash);
                }
            } else {
                // 模式二：未携带 Token，撤销当前用户所有 Refresh Token
                String userId = currentUser.getUserId();
                if (userId != null && !userId.isBlank()) {
                    refreshTokenRepository.revokeAllByUserId(userId);
                }
            }

            return ResponseEntity.ok(ApiResponse.success(null));

        } catch (Exception e) {
            // 登出操作即使失败也返回成功，避免信息泄露
            return ResponseEntity.ok(ApiResponse.success(null));
        }
    }

    /**
     * 获取当前用户信息
     * @return 当前登录用户信息
     */
    @GetMapping("/me")
    public ResponseEntity<ApiResponse<AuthUserDTO>> getCurrentUser() {
        String userId = currentUser.getUserId();
        if (userId == null || userId.isBlank()) {
            return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                    .body(ApiResponse.error(401, "UNAUTHORIZED"));
        }

        User user = userService.getUserById(userId);
        AuthUserDTO userDTO = convertToAuthUserDTO(user);
        return ResponseEntity.ok(ApiResponse.success(userDTO));
    }

    /**
     * 修改密码
     * @param request 修改密码请求
     * @return 成功响应
     */
    @PostMapping("/change-password")
    public ResponseEntity<ApiResponse<Void>> changePassword(@RequestBody ChangePasswordRequest request) {
        try {
            // 1. 从 CurrentUser 获取用户 ID
            String userId = currentUser.getUserId();

            // 2. 用户 ID 为空，返回 401 UNAUTHORIZED
            if (userId == null || userId.isBlank()) {
                return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                        .body(ApiResponse.error(401, "UNAUTHORIZED"));
            }

            // 3. 校验参数
            String oldPassword = request.getOldPassword();
            String newPassword = request.getNewPassword();

            if (oldPassword == null || oldPassword.isBlank()) {
                return ResponseEntity.badRequest()
                        .body(ApiResponse.error(400, "OLD_PASSWORD_REQUIRED"));
            }

            if (newPassword == null || newPassword.isBlank()) {
                return ResponseEntity.badRequest()
                        .body(ApiResponse.error(400, "NEW_PASSWORD_REQUIRED"));
            }

            if (newPassword.length() < 6) {
                return ResponseEntity.badRequest()
                        .body(ApiResponse.error(400, "NEW_PASSWORD_TOO_SHORT"));
            }

            // 4. 获取用户
            User user = userService.getUserById(userId);

            // 5. 验证旧密码
            if (!passwordEncoder.matches(oldPassword, user.getPasswordHash())) {
                return ResponseEntity.badRequest()
                        .body(ApiResponse.error(400, "INVALID_OLD_PASSWORD"));
            }

            // 6. 更新密码
            userService.updatePasswordDirect(userId, newPassword);

            // 7. 撤销该用户所有 Refresh Token（强制重新登录）
            refreshTokenRepository.revokeAllByUserId(userId);

            // 8. 返回成功
            return ResponseEntity.ok(ApiResponse.success(null));

        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(ApiResponse.error(500, "PASSWORD_CHANGE_FAILED"));
        }
    }

    private AuthUserDTO convertToAuthUserDTO(User user) {
        AuthUserDTO dto = new AuthUserDTO();
        dto.setId(user.getId());
        dto.setPhone(user.getPhone());
        dto.setName(user.getName());
        dto.setAvatar(user.getAvatar());
        dto.setRole(user.getRole() != null ? user.getRole().getValue() : null);
        dto.setStatus(user.getStatus() != null ? user.getStatus().getValue() : null);
        if (user.getCreatedAt() != null) {
            dto.setCreatedAt(user.getCreatedAt().format(DATETIME_FORMAT));
        }
        if (user.getUpdatedAt() != null) {
            dto.setUpdatedAt(user.getUpdatedAt().format(DATETIME_FORMAT));
        }
        return dto;
    }

    /**
     * 计算字符串的 SHA-256 哈希值
     * @param input 输入字符串
     * @return 十六进制哈希字符串
     */
    private String sha256Hash(String input) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] hash = md.digest(input.getBytes(StandardCharsets.UTF_8));
            return String.format("%0" + (hash.length * 2) + "x", new BigInteger(1, hash));
        } catch (NoSuchAlgorithmException e) {
            throw new RuntimeException("SHA-256 algorithm not available", e);
        }
    }
}
