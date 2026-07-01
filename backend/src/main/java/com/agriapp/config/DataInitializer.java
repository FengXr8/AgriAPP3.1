package com.agriapp.config;

import com.agriapp.user.model.User;
import com.agriapp.user.model.UserRole;
import com.agriapp.user.model.UserStatus;
import com.agriapp.user.repository.UserRepository;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.password.PasswordEncoder;

import java.time.LocalDateTime;
import java.util.UUID;
import java.util.Optional;

@Configuration
public class DataInitializer {

    @Bean
    public CommandLineRunner initData(UserRepository userRepository, PasswordEncoder passwordEncoder) {
        return args -> {
            createOrUpdateTestUser(userRepository, passwordEncoder, "user_test001", "13800138000", "测试用户");
            createOrUpdateTestUser(userRepository, passwordEncoder, "user_test002", "13900139000", "张三");
        };
    }

    private void createOrUpdateTestUser(UserRepository userRepository, PasswordEncoder passwordEncoder,
                                        String userId, String phone, String name) {
        Optional<User> existingUserOpt = userRepository.findByPhone(phone);
        
        if (existingUserOpt.isPresent()) {
            User user = existingUserOpt.get();
            if (user.getPasswordHash() == null || user.getPasswordHash().isEmpty() || 
                !passwordEncoder.matches("123456", user.getPasswordHash())) {
                user.setPasswordHash(passwordEncoder.encode("123456"));
                user.setUpdatedAt(LocalDateTime.now());
                userRepository.update(user);
                System.out.println("=== 测试用户密码已更新 ===");
                System.out.println("手机号: " + phone);
                System.out.println("密码: 123456");
            }
        } else {
            User user = new User();
            user.setId(userId);
            user.setPhone(phone);
            user.setPasswordHash(passwordEncoder.encode("123456"));
            user.setName(name);
            user.setRole(UserRole.FARMER);
            user.setStatus(UserStatus.ACTIVE);
            user.setCreatedAt(LocalDateTime.now());
            user.setUpdatedAt(LocalDateTime.now());
            user.setDeleted(0);
            userRepository.save(user);
            System.out.println("=== 测试用户创建成功 ===");
            System.out.println("手机号: " + phone);
            System.out.println("密码: 123456");
        }
    }
}
