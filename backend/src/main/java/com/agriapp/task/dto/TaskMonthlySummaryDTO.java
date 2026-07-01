package com.agriapp.task.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class TaskMonthlySummaryDTO {

    private String date;
    private int count;
    private String solarTerm;
}