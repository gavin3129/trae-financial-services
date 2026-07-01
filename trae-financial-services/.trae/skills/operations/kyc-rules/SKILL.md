# kyc-rules

## 描述
对解析后的客户字段执行KYC规则引擎校验，输出规则命中列表与综合风险评级。

## 适用场景
- 新客户开户合规审查
- 存量客户定期风险复评
- 反洗钱与制裁名单实时筛查

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| client_id | string | 客户唯一标识 |
| parsed_fields | dict | kyc-doc-parse输出的结构化字段 |
| check_lists | list[str] | 可选，指定筛查名单，如["AML","Sanctions","PEP"] |
| jurisdiction | string | 监管辖区，如"CN/HK/US" |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| rule_hits | list[dict] | 规则命中列表，含规则名、风险等级、命中原因 |
| risk_rating | string | 综合风险评级：低/中/高 |
| screening_summary | dict | 各名单筛查结果摘要 |
| alerts | list[str] | 需人工复核的预警事项 |
| decision | string | 系统建议：通过/有条件通过/拒绝 |

## 工作流
1. 接收解析后的客户字段，进行基础完整性校验（必填项缺失标记）。
2. 执行反洗钱（AML）规则：交易行为模式、资金来源、职业与收入匹配度等。
3. 执行制裁名单（Sanctions）筛查：比对联合国、OFAC、欧盟等制裁名单。
4. 执行政治公众人物（PEP）筛查：比对PEP数据库及亲属关联。
5. 执行地域风险与行业风险规则：高风险国家/地区、敏感行业加权。
6. 汇总所有规则命中结果，按权重计算综合风险评分，映射为低/中/高评级。
7. 根据评级输出系统建议（通过/有条件通过/拒绝）及需人工复核的预警事项。

## 数据源
- 本地模板/计算（规则引擎、评分模型）
- 外部名单数据（制裁名单、PEP名单，需定期更新）

## 示例
### 示例1
输入:
```json
{
  "client_id": "C2026001",
  "parsed_fields": {
    "full_name": "张三",
    "nationality": "CN",
    "occupation": "政府官员",
    "address": "北京市XX区",
    "ubo": "本人"
  },
  "check_lists": ["AML","Sanctions","PEP"],
  "jurisdiction": "CN"
}
```
输出:
```json
{
  "rule_hits": [
    {"rule": "PEP筛查", "risk_level": "中", "reason": "客户职业为政府官员，命中PEP名单"},
    {"rule": "职业敏感", "risk_level": "中", "reason": "政府官员需增强尽职调查"}
  ],
  "risk_rating": "中",
  "screening_summary": {"AML": "未命中", "Sanctions": "未命中", "PEP": "命中"},
  "alerts": ["请补充客户财富来源说明", "建议每12个月复评一次"],
  "decision": "有条件通过"
}
```
