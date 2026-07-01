#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
validate_output.py
用途：验证子代理输出的 JSON 是否符合对应的 JSON Schema。

功能说明：
    - 通过命令行接收 schema 文件路径和待验证的 JSON 文件路径
    - 使用 jsonschema 库执行严格校验
    - 支持 --verbose 模式输出详细错误信息
    - 验证失败时返回非零退出码，并打印具体错误路径和消息
    - 验证通过时打印 "VALIDATION PASSED"

用法示例：
    python validate_output.py --schema orchestrator/schemas/earnings-reviewer/transcript-reader.json --input output.json
    python validate_output.py --schema schema.json --input data.json --verbose
"""

import argparse
import json
import sys
from pathlib import Path

try:
    import jsonschema
    from jsonschema import validate, ValidationError, SchemaError
except ImportError:
    print("错误：未安装 jsonschema 库。请执行：pip install jsonschema")
    sys.exit(1)


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="验证 JSON 文件是否符合指定的 JSON Schema。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s --schema schema.json --input data.json
  %(prog)s --schema schema.json --input data.json --verbose
        """
    )
    parser.add_argument(
        "--schema",
        required=True,
        help="JSON Schema 文件路径"
    )
    parser.add_argument(
        "--input",
        required=True,
        help="待验证的 JSON 文件路径"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="输出详细的验证错误信息"
    )
    return parser.parse_args()


def load_json_file(file_path: str, file_label: str) -> dict:
    """
    加载 JSON 文件并返回解析后的字典。

    Args:
        file_path: 文件路径
        file_label: 文件类型标签（用于错误提示）

    Returns:
        解析后的字典对象

    Raises:
        SystemExit: 文件不存在或解析失败时退出程序
    """
    path = Path(file_path)
    if not path.exists():
        print(f"错误：{file_label} 文件不存在：{file_path}")
        sys.exit(2)

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"错误：{file_label} 文件 JSON 解析失败：{file_path}")
        print(f"  详情：{e}")
        sys.exit(3)
    except Exception as e:
        print(f"错误：无法读取 {file_label} 文件：{file_path}")
        print(f"  详情：{e}")
        sys.exit(4)


def format_validation_error(error: ValidationError, verbose: bool = False) -> str:
    """
    格式化单个验证错误信息。

    Args:
        error: jsonschema.ValidationError 对象
        verbose: 是否输出详细信息

    Returns:
        格式化后的错误描述字符串
    """
    path = "/".join(str(p) for p in error.path) if error.path else "<root>"
    schema_path = "/".join(str(p) for p in error.schema_path) if error.schema_path else "<root>"

    lines = [
        f"  [错误路径] {path}",
        f"  [错误消息] {error.message}",
    ]

    if verbose:
        lines.extend([
            f"  [失效值]   {error.instance}",
            f"  [Schema路径] {schema_path}",
            f"  [验证器]   {error.validator}",
        ])
        if error.validator_value is not None:
            lines.append(f"  [约束值]   {error.validator_value}")
        if error.context:
            lines.append(f"  [上下文]   包含 {len(error.context)} 个子错误")

    return "\n".join(lines)


def validate_json(schema_data: dict, input_data: dict, verbose: bool = False) -> tuple[bool, list[str]]:
    """
    执行 JSON Schema 验证。

    Args:
        schema_data: Schema 字典
        input_data: 待验证的 JSON 字典
        verbose: 是否输出详细信息

    Returns:
        (是否通过, 错误信息列表)
    """
    try:
        validate(instance=input_data, schema=schema_data)
        return True, []
    except ValidationError as e:
        errors = []
        # jsonschema 的 validate() 在 Draft7Validator 等类中可收集所有错误，
        # 但 validate() 函数在首次错误时抛出。为收集所有错误，使用 Validator 类。
        cls = jsonschema.Draft7Validator
        if "$schema" in schema_data:
            schema_uri = schema_data["$schema"]
            if "draft-04" in schema_uri or "draft04" in schema_uri:
                cls = jsonschema.Draft4Validator
            elif "draft-06" in schema_uri or "draft06" in schema_uri:
                cls = jsonschema.Draft6Validator
            elif "draft-2019-09" in schema_uri:
                cls = jsonschema.Draft201909Validator
            elif "draft-2020-12" in schema_uri:
                cls = jsonschema.Draft202012Validator

        validator = cls(schema_data)
        all_errors = sorted(validator.iter_errors(input_data), key=lambda err: err.path)

        for idx, err in enumerate(all_errors, 1):
            err_msg = format_validation_error(err, verbose=verbose)
            errors.append(f"错误 #{idx}\n{err_msg}")

        return False, errors
    except SchemaError as e:
        return False, [f"Schema 本身无效：{e.message}"]


def main() -> int:
    """主入口函数。"""
    args = parse_args()

    schema_data = load_json_file(args.schema, "Schema")
    input_data = load_json_file(args.input, "输入 JSON")

    passed, errors = validate_json(schema_data, input_data, verbose=args.verbose)

    if passed:
        print("VALIDATION PASSED")
        return 0
    else:
        print("VALIDATION FAILED")
        print(f"共发现 {len(errors)} 处错误：\n")
        for err in errors:
            print(err)
            print()
        return 1


if __name__ == "__main__":
    sys.exit(main())
