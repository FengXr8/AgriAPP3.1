package com.agriapp.user.service;

import com.agriapp.user.model.User;
import com.agriapp.user.model.UserRole;
import com.agriapp.user.model.UserStatus;
import com.agriapp.user.repository.UserRepository;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.UUID;

/**
 * 用户业务服务层
 * 封装用户相关的业务逻辑，包括创建、查询、更新、删除等操作
 */
@Service
public class UserService {

    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;

    public UserService(UserRepository userRepository, PasswordEncoder passwordEncoder) {
        this.userRepository = userRepository;
        this.passwordEncoder = passwordEncoder;
    }

    /**
     * 根据 ID 查询用户
     * @param id 用户ID
     * @return 用户对象
     * @throws RuntimeException 用户不存在时抛出
     */
    public User getUserById(String id) {
        return userRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("用户不存在: " + id));
    }

    /**
     * 根据手机号查询用户
     * @param phone 手机号
     * @return 用户对象
     * @throws RuntimeException 用户不存在时抛出
     */
    public User getUserByPhone(String phone) {
        return userRepository.findByPhone(phone)
                .orElseThrow(() -> new RuntimeException("用户不存在: " + phone));
    }

    /**
     * 检查手机号是否已存在
     * @param phone 手机号
     * @return true 表示已存在
     */
    public boolean existsByPhone(String phone) {
        return userRepository.existsByPhone(phone);
    }

    /**
     * 创建新用户
     * @param phone 手机号
     * @param password 明文密码
     * @param name 用户昵称
     * @return 创建后的用户对象
     */
    public User createUser(String phone, String password, String name) {
        LocalDateTime now = LocalDateTime.now();
        User user = new User();
        user.setId(generateUserId());
        user.setPhone(phone);
        user.setPasswordHash(passwordEncoder.encode(password));
        user.setName(name);
        user.setRole(UserRole.FARMER);
        user.setStatus(UserStatus.ACTIVE);
        user.setCreatedAt(now);
        user.setUpdatedAt(now);
        user.setDeleted(0);
        userRepository.save(user);
        return user;
    }

    /**
     * 更新用户信息
     * @param user 用户对象
     */
    public void updateUser(User user) {
        user.setUpdatedAt(LocalDateTime.now());
        userRepository.update(user);
    }

    /**
     * 修改密码（验证旧密码）
     * @param id 用户ID
     * @param oldPassword 旧密码（明文）
     * @param newPassword 新密码（明文）
     * @throws RuntimeException 旧密码错误时抛出
     */
    public void updatePassword(String id, String oldPassword, String newPassword) {
        User user = getUserById(id);
        if (!passwordEncoder.matches(oldPassword, user.getPasswordHash())) {
            throw new RuntimeException("旧密码错误");
        }
        userRepository.updatePassword(id, passwordEncoder.encode(newPassword));
    }

    /**
     * 直接更新密码（用于重置密码，无需验证旧密码）
     * @param id 用户ID
     * @param newPassword 新密码（明文）
     */
    public void updatePasswordDirect(String id, String newPassword) {
        userRepository.updatePassword(id, passwordEncoder.encode(newPassword));
    }

    /**
     * 软删除用户
     * @param id 用户ID
     */
    public void softDelete(String id) {
        userRepository.softDelete(id);
    }

    /**
     * 生成用户ID
     * 格式：user_ + UUID（无连字符）
     * @return 用户ID
     */
    private String generateUserId() {
        return "user_" + UUID.randomUUID().toString().replace("-", "");
    }
}
