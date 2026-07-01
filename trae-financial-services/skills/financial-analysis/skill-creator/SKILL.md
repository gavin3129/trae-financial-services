# skill-creator

## 描述
根据用户提供的Skill信息自动生成符合项目规范的SKILL.md模板文件，并配套生成init_skill.py初始化脚本。

## 适用场景
- 快速创建新的Skill定义文档
- 统一项目内Skill文档格式规范
- 新成员 onboarding 时降低文档编写门槛

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| skill_name | string | Skill英文名称（kebab-case） |
| description | string | 一句话描述用途 |
| scenarios | list[str] | 适用场景列表 |
| inputs | list[dict] | 输入字段列表，每项含字段名、类型、说明 |
| outputs | list[dict] | 输出字段列表，每项含字段名、类型、说明 |
| workflow | list[str] | 工作流步骤列表 |
| data_sources | list[str] | 数据源列表（可选） |
| example_input | dict | 示例输入（可选） |
| example_output | dict | 示例输出（可选） |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| skill_md_path | string | 生成的SKILL.md文件路径 |
| init_py_path | string | 生成的init_skill.py文件路径 |
| skill_dir | string | 创建的Skill目录路径 |

## 工作流
1. 接收用户输入的Skill元数据，校验skill_name是否符合kebab-case规范。
2. 在指定父目录下创建以skill_name命名的子目录。
3. 基于统一模板生成SKILL.md，包含：Skill名称、描述、适用场景、输入输出表格、工作流、数据源、示例。
4. 生成init_skill.py脚本，脚本功能包括：
   - 读取同目录下的SKILL.md并解析为结构化字典
   - 校验必要字段完整性
   - 提供命令行入口，支持`python init_skill.py --validate`进行自检
5. 返回生成的文件路径。

## 数据源
- 本地模板/计算（SKILL.md模板与init_skill.py模板）

## 示例
### 示例1
输入:
```json
{
  "skill_name": "demo-skill",
  "description": "演示Skill创建向导的功能。",
  "scenarios": ["快速原型开发", "文档标准化"],
  "inputs": [
    {"name": "param_a", "type": "string", "desc": "参数A"}
  ],
  "outputs": [
    {"name": "result", "type": "dict", "desc": "计算结果"}
  ],
  "workflow": ["步骤1：读取输入", "步骤2：处理逻辑", "步骤3：返回输出"],
  "data_sources": ["本地模板/计算"],
  "example_input": {"param_a": "hello"},
  "example_output": {"result": "world"}
}
```
输出:
```json
{
  "skill_md_path": "/skills/demo-skill/SKILL.md",
  "init_py_path": "/skills/demo-skill/init_skill.py",
  "skill_dir": "/skills/demo-skill"
}
```

## init_skill.py 脚本说明
生成的 `init_skill.py` 位于Skill目录下，提供以下能力：
- `parse_skill_md()`：读取同级目录的SKILL.md，解析YAML风格 front matter（如有）及Markdown内容，返回结构化字典。
- `validate_skill(data)`：校验必要字段（描述、输入、输出、工作流）是否完整，返回校验结果与错误列表。
- 命令行入口：`python init_skill.py --validate` 执行校验并输出结果。
- 该脚本作为每个Skill的自检工具，确保文档符合项目规范后方可提交。
