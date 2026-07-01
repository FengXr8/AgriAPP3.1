package com.agriapp.task.dto;

import com.fasterxml.jackson.annotation.JsonFormat;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class TaskDTO {

    private String id;
    private String userId;
    private String farmId;
    private String plotId;
    private String cropId;
    private String title;
    private String taskType;
    private String description;

    @JsonFormat(pattern = "yyyy-MM-dd")
    private LocalDate planDate;

    @JsonFormat(pattern = "HH:mm:ss")
    private LocalTime startTime;

    @JsonFormat(pattern = "HH:mm:ss")
    private LocalTime endTime;

    private String priority;
    private String status;

    @JsonFormat(pattern = "yyyy-MM-dd")
    private LocalDate actualDate;

    @JsonFormat(pattern = "yyyy-MM-dd'T'HH:mm:ss.SSS")
    private LocalDateTime createdAt;

    @JsonFormat(pattern = "yyyy-MM-dd'T'HH:mm:ss.SSS")
    private LocalDateTime updatedAt;

    private Integer deleted;
}