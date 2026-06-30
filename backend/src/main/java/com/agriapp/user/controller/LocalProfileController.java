package com.agriapp.user.controller;

import com.agriapp.auth.util.CurrentUser;
import com.agriapp.common.ApiResponse;
import com.agriapp.user.dto.UserDTO;
import com.agriapp.user.dto.UserStatsDTO;
import com.agriapp.user.model.User;
import com.agriapp.user.service.UserService;
import org.springframework.context.annotation.Profile;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.format.DateTimeFormatter;

/**
 * 本地环境个人中心控制器
 * 从数据库读取真实用户数据
 */
@RestController
@RequestMapping("/api/profile")
@Profile("local")
public class LocalProfileController {

    private final UserService userService;
    private final CurrentUser currentUser;
    private static final DateTimeFormatter DATETIME_FORMAT = DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH:mm:ss'Z'");

    public LocalProfileController(UserService userService, CurrentUser currentUser) {
        this.userService = userService;
        this.currentUser = currentUser;
    }

    @GetMapping
    public ResponseEntity<ApiResponse<UserDTO>> getProfile() {
        String userId = currentUser.getUserId();
        if (userId == null || userId.isBlank()) {
            return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                    .body(ApiResponse.error(401, "未登录或登录已过期"));
        }
        try {
            User user = userService.getUserById(userId);
            UserDTO userDTO = convertToDTO(user);
            return ResponseEntity.ok(ApiResponse.success(userDTO));
        } catch (RuntimeException e) {
            return ResponseEntity.status(HttpStatus.NOT_FOUND)
                    .body(ApiResponse.error(404, "用户不存在"));
        }
    }

    @GetMapping("/stats")
    public ResponseEntity<ApiResponse<UserStatsDTO>> getUserStats() {
        String userId = currentUser.getUserId();
        if (userId == null || userId.isBlank()) {
            return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                    .body(ApiResponse.error(401, "未登录或登录已过期"));
        }
        UserStatsDTO stats = new UserStatsDTO();
        stats.setCropCount(90);
        stats.setRecognitionCount(23);
        stats.setCheckInDays(7);
        stats.setLikesCount(42);
        stats.setTodayTasks(3);
        return ResponseEntity.ok(ApiResponse.success(stats));
    }

    private UserDTO convertToDTO(User user) {
        UserDTO dto = new UserDTO();
        dto.setId(user.getId());
        dto.setPhone(maskPhone(user.getPhone()));
        dto.setName(user.getName());
        dto.setAvatar(user.getAvatar());
        dto.setRole(user.getRole() != null ? user.getRole().getValue() : null);
        dto.setStatus(user.getStatus() != null ? user.getStatus().getValue() : null);
        dto.setPlantingDays(128);
        dto.setLevel("初级农艺师");
        if (user.getCreatedAt() != null) {
            dto.setCreatedAt(user.getCreatedAt().format(DATETIME_FORMAT));
        }
        if (user.getUpdatedAt() != null) {
            dto.setUpdatedAt(user.getUpdatedAt().format(DATETIME_FORMAT));
        }
        return dto;
    }

    private String maskPhone(String phone) {
        if (phone == null || phone.length() < 7) {
            return phone;
        }
        return phone.substring(0, 3) + "****" + phone.substring(7);
    }
}
