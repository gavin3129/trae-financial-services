(function() {
  var style = getComputedStyle(document.documentElement);
  var accent = style.getPropertyValue('--accent').trim();
  var accent2 = style.getPropertyValue('--accent2').trim();
  var accent3 = style.getPropertyValue('--accent3').trim();
  var ink = style.getPropertyValue('--ink').trim();
  var muted = style.getPropertyValue('--muted').trim();
  var rule = style.getPropertyValue('--rule').trim();
  var bg = style.getPropertyValue('--bg').trim();
  var bg2 = style.getPropertyValue('--bg2').trim();
  var bg3 = style.getPropertyValue('--bg3').trim();
  var green = style.getPropertyValue('--green').trim();

  // ========== Chart 1: Radar ==========
  var chartRadar = echarts.init(document.getElementById('chart-radar'), null, { renderer: 'svg' });
  chartRadar.setOption({
    animation: false,
    tooltip: { appendToBody: true },
    legend: {
      data: ['DeepSeek-V4-Pro', 'GLM-5.2', 'Kimi-K2.7-Code', 'Doubao-Seed-2.1-Pro'],
      bottom: 0,
      textStyle: { color: ink, fontSize: 13 },
      itemGap: 20
    },
    radar: {
      indicator: [
        { name: '数据准确性', max: 5 },
        { name: '分析深度', max: 5 },
        { name: '结论可执行性', max: 5 },
        { name: '工程化产出', max: 5 },
        { name: '响应速度', max: 5 },
        { name: '自我诚实度', max: 5 }
      ],
      center: ['50%', '48%'],
      radius: '65%',
      axisName: { color: ink, fontSize: 13, fontWeight: 600 },
      splitLine: { lineStyle: { color: rule } },
      splitArea: { areaStyle: { color: [bg2, bg] } },
      axisLine: { lineStyle: { color: rule } }
    },
    series: [{
      type: 'radar',
      data: [
        {
          value: [5.0, 4.67, 4.33, 4.67, 4.0, 4.33],
          name: 'DeepSeek-V4-Pro',
          lineStyle: { color: accent, width: 2.5 },
          areaStyle: { color: accent + '33' },
          itemStyle: { color: accent }
        },
        {
          value: [5.0, 4.0, 4.0, 4.0, 4.67, 4.33],
          name: 'GLM-5.2',
          lineStyle: { color: accent2, width: 2.5 },
          areaStyle: { color: accent2 + '22' },
          itemStyle: { color: accent2 }
        },
        {
          value: [5.0, 4.0, 4.0, 4.0, 4.0, 4.33],
          name: 'Kimi-K2.7-Code',
          lineStyle: { color: green, width: 2.5 },
          areaStyle: { color: green + '22' },
          itemStyle: { color: green }
        },
        {
          value: [4.33, 3.0, 4.0, 3.0, 2.67, 4.0],
          name: 'Doubao-Seed-2.1-Pro',
          lineStyle: { color: accent3, width: 2.5 },
          areaStyle: { color: accent3 + '22' },
          itemStyle: { color: accent3 }
        }
      ]
    }]
  });
  window.addEventListener('resize', function() { chartRadar.resize(); });

  // ========== Chart 2: Task Comparison ==========
  var chartTasks = echarts.init(document.getElementById('chart-tasks'), null, { renderer: 'svg' });
  chartTasks.setOption({
    animation: false,
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, appendToBody: true },
    legend: {
      data: ['DeepSeek-V4-Pro', 'GLM-5.2', 'Kimi-K2.7-Code', 'Doubao-Seed-2.1-Pro'],
      bottom: 0,
      textStyle: { color: ink, fontSize: 13 },
      itemGap: 20
    },
    grid: { left: '8%', right: '5%', bottom: '15%', top: '8%' },
    xAxis: {
      type: 'category',
      data: ['Task A\n财报点评', 'Task B\n可比分析', 'Task C\nDCF估值'],
      axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: ink, fontSize: 13, lineHeight: 18 }
    },
    yAxis: {
      type: 'value',
      max: 30,
      name: '得分',
      nameTextStyle: { color: muted, fontSize: 12 },
      axisLine: { show: false },
      axisLabel: { color: muted, fontSize: 12 },
      splitLine: { lineStyle: { color: rule } }
    },
    series: [
      {
        name: 'DeepSeek-V4-Pro',
        type: 'bar',
        data: [27, 27, 27],
        itemStyle: { color: accent, borderRadius: [4, 4, 0, 0] },
        barWidth: '18%'
      },
      {
        name: 'GLM-5.2',
        type: 'bar',
        data: [26, 26, 26],
        itemStyle: { color: accent2, borderRadius: [4, 4, 0, 0] },
        barWidth: '18%'
      },
      {
        name: 'Kimi-K2.7-Code',
        type: 'bar',
        data: [25, 25, 26],
        itemStyle: { color: green, borderRadius: [4, 4, 0, 0] },
        barWidth: '18%'
      },
      {
        name: 'Doubao-Seed-2.1-Pro',
        type: 'bar',
        data: [23, 20, 20],
        itemStyle: { color: accent3, borderRadius: [4, 4, 0, 0] },
        barWidth: '18%'
      }
    ]
  });
  window.addEventListener('resize', function() { chartTasks.resize(); });

  // ========== Chart 3: Speed ==========
  var chartSpeed = echarts.init(document.getElementById('chart-speed'), null, { renderer: 'svg' });
  chartSpeed.setOption({
    animation: false,
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, appendToBody: true, formatter: function(params) {
      var html = params[0].name + '<br/>';
      params.forEach(function(p) {
        if (p.value !== '-' && p.value != null) {
          html += p.marker + p.seriesName + ': ' + Math.floor(p.value / 60) + 'm' + (p.value % 60) + 's<br/>';
        }
      });
      return html;
    }},
    legend: {
      data: ['DeepSeek-V4-Pro', 'GLM-5.2', 'Kimi-K2.7-Code', 'Doubao-Seed-2.1-Pro'],
      bottom: 0,
      textStyle: { color: ink, fontSize: 13 },
      itemGap: 20
    },
    grid: { left: '8%', right: '5%', bottom: '15%', top: '8%' },
    xAxis: {
      type: 'category',
      data: ['Task A\n财报点评', 'Task B\n可比分析', 'Task C\nDCF估值'],
      axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: ink, fontSize: 13, lineHeight: 18 }
    },
    yAxis: {
      type: 'value',
      name: '耗时（秒）',
      nameTextStyle: { color: muted, fontSize: 12 },
      axisLine: { show: false },
      axisLabel: { color: muted, fontSize: 12 },
      splitLine: { lineStyle: { color: rule } }
    },
    series: [
      {
        name: 'DeepSeek-V4-Pro',
        type: 'bar',
        data: [116, 134, 646],
        itemStyle: { color: accent, borderRadius: [4, 4, 0, 0] },
        barWidth: '18%',
        label: { show: true, position: 'top', color: accent, fontSize: 11, formatter: '{c}s' }
      },
      {
        name: 'GLM-5.2',
        type: 'bar',
        data: [110, 192, 785],
        itemStyle: { color: accent2, borderRadius: [4, 4, 0, 0] },
        barWidth: '18%',
        label: { show: true, position: 'top', color: accent2, fontSize: 11, formatter: '{c}s' }
      },
      {
        name: 'Kimi-K2.7-Code',
        type: 'bar',
        data: [150, 443, 707],
        itemStyle: { color: green, borderRadius: [4, 4, 0, 0] },
        barWidth: '18%',
        label: { show: true, position: 'top', color: green, fontSize: 11, formatter: '{c}s' }
      },
      {
        name: 'Doubao-Seed-2.1-Pro',
        type: 'bar',
        data: [168, 626, 981],
        itemStyle: { color: accent3, borderRadius: [4, 4, 0, 0] },
        barWidth: '18%',
        label: { show: true, position: 'top', color: accent3, fontSize: 11, formatter: '{c}s' }
      }
    ]
  });
  window.addEventListener('resize', function() { chartSpeed.resize(); });

  // ========== Chart 4: Heatmap ==========
  var heatmapModels = ['DeepSeek-V4-Pro', 'GLM-5.2', 'Kimi-K2.7-Code', 'Doubao-Seed-2.1-Pro'];
  var heatmapDims = [
    'A·数据准确', 'A·分析深度', 'A·结论执行', 'A·工程产出', 'A·响应速度', 'A·诚实度',
    'B·数据准确', 'B·分析深度', 'B·结论执行', 'B·工程产出', 'B·响应速度', 'B·诚实度',
    'C·数据准确', 'C·分析深度', 'C·结论执行', 'C·工程产出', 'C·响应速度', 'C·诚实度'
  ];

  // Data: [x_index, y_index, value]
  var heatmapData = [];
  // DeepSeek-V4-Pro (y=0)
  var deepseekScores = [5,4,4,4,5,5, 5,5,4,5,4,4, 5,5,5,5,3,4];
  // GLM-5.2 (y=1)
  var glmScores = [5,4,4,4,5,4, 5,4,4,4,5,4, 5,4,4,4,4,5];
  // Kimi (y=2)
  var kimiScores = [5,4,4,4,4,4, 5,4,4,4,4,4, 5,4,4,4,4,5];
  // Doubao (y=3)
  var doubaoScores = [5,3,4,3,4,4, 4,3,4,3,2,4, 4,3,4,3,2,4];

  for (var xi = 0; xi < 18; xi++) {
    heatmapData.push([xi, 0, deepseekScores[xi]]);
    heatmapData.push([xi, 1, glmScores[xi]]);
    heatmapData.push([xi, 2, kimiScores[xi]]);
    heatmapData.push([xi, 3, doubaoScores[xi]]);
  }

  var chartHeatmap = echarts.init(document.getElementById('chart-heatmap'), null, { renderer: 'svg' });
  chartHeatmap.setOption({
    animation: false,
    tooltip: {
      appendToBody: true,
      formatter: function(params) {
        var model = heatmapModels[params.value[1]];
        var dim = heatmapDims[params.value[0]];
        var val = params.value[2];
        return model + ' / ' + dim + ': ' + (val === '-' ? 'N/A (未测)' : val + ' 分');
      }
    },
    grid: { left: '15%', right: '5%', bottom: '10%', top: '8%' },
    xAxis: {
      type: 'category',
      data: heatmapDims,
      splitArea: { show: false },
      axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: ink, fontSize: 10, rotate: 45, interval: 0 }
    },
    yAxis: {
      type: 'category',
      data: heatmapModels,
      splitArea: { show: false },
      axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: ink, fontSize: 13 }
    },
    visualMap: {
      min: 2,
      max: 5,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: 0,
      textStyle: { color: muted, fontSize: 11 },
      inRange: { color: [bg3, accent2 + '88', accent + '88', accent] },
      outOfRange: { color: 'transparent' }
    },
    series: [{
      type: 'heatmap',
      data: heatmapData,
      label: {
        show: true,
        color: ink,
        fontSize: 13,
        fontWeight: 700,
        formatter: function(params) {
          return params.value[2] === '-' ? 'N/A' : params.value[2];
        }
      },
      emphasis: {
        itemStyle: { shadowBlur: 10, shadowColor: accent + '88' }
      },
      itemStyle: {
        borderColor: bg,
        borderWidth: 2
      }
    }]
  });
  window.addEventListener('resize', function() { chartHeatmap.resize(); });

  // ========== Chart 5: Scatter ==========
  var chartScatter = echarts.init(document.getElementById('chart-scatter'), null, { renderer: 'svg' });
  chartScatter.setOption({
    animation: false,
    tooltip: {
      appendToBody: true,
      formatter: function(params) {
        return params.name + '<br/>平均分: ' + params.value[1] + '/30<br/>总耗时: ' + Math.floor(params.value[0] / 60) + 'm' + (params.value[0] % 60) + 's';
      }
    },
    grid: { left: '10%', right: '8%', bottom: '12%', top: '10%' },
    xAxis: {
      type: 'value',
      name: '总耗时（秒）',
      nameLocation: 'middle',
      nameGap: 35,
      nameTextStyle: { color: muted, fontSize: 13 },
      min: 700,
      max: 1900,
      axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: muted, fontSize: 12, formatter: function(val) { return Math.floor(val/60) + 'm'; } },
      splitLine: { lineStyle: { color: rule } }
    },
    yAxis: {
      type: 'value',
      name: '平均分（/30）',
      nameLocation: 'middle',
      nameGap: 40,
      nameTextStyle: { color: muted, fontSize: 13 },
      min: 18,
      max: 29,
      axisLine: { show: false },
      axisLabel: { color: muted, fontSize: 12 },
      splitLine: { lineStyle: { color: rule } }
    },
    series: [
      {
        name: '参考线',
        type: 'line',
        data: [[700, 25], [1900, 25]],
        lineStyle: { color: rule, type: 'dashed', width: 1 },
        symbol: 'none',
        silent: true
      },
      {
        name: '参考线',
        type: 'line',
        data: [[1100, 18], [1100, 29]],
        lineStyle: { color: rule, type: 'dashed', width: 1 },
        symbol: 'none',
        silent: true
      },
      {
        name: '模型',
        type: 'scatter',
        symbolSize: 28,
        data: [
          { value: [896, 27.0], name: 'DeepSeek-V4-Pro', itemStyle: { color: accent } },
          { value: [1087, 26.0], name: 'GLM-5.2', itemStyle: { color: accent2 } },
          { value: [1300, 25.33], name: 'Kimi-K2.7-Code', itemStyle: { color: green } },
          { value: [1775, 21.0], name: 'Doubao-Seed-2.1-Pro', itemStyle: { color: accent3 } }
        ],
        label: {
          show: true,
          position: 'top',
          color: ink,
          fontSize: 13,
          fontWeight: 700,
          formatter: function(params) { return params.name; }
        }
      }
    ],
    graphic: [
      {
        type: 'text',
        left: '58%',
        top: '15%',
        style: { text: '理想区域', fill: green, fontSize: 12, fontWeight: 600 }
      },
      {
        type: 'text',
        left: '70%',
        top: '75%',
        style: { text: '慢+低分', fill: muted, fontSize: 12 }
      }
    ]
  });
  window.addEventListener('resize', function() { chartScatter.resize(); });

})();
