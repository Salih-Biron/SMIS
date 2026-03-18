import ast
import json
import re
import sys
from pathlib import Path

import SMIS_card


USER_FILE = Path(__file__).with_name("users.json")
# 首次运行时自动生成一个默认账号，兼容原项目直接登录的使用方式。
DEFAULT_USERS = {
    "qinwenjie": {
        "password": "qinwenjie",
        "phone_answer": "13800138000",
        "email_answer": "qinwenjie@example.com",
    }
}


def verify_phone(phone):
    pattern = r"^1\d{10}$"
    return re.match(pattern, phone) is not None


def verify_email(email):
    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    return re.match(pattern, email) is not None


def normalize_account(account):
    return account.strip()


def normalize_email(email):
    # 邮箱密保按不区分大小写处理，避免用户输入大小写不同导致验证失败。
    return email.strip().lower()


def ensure_user_file():
    if USER_FILE.exists():
        return
    save_users(DEFAULT_USERS)


def load_users():
    ensure_user_file()
    try:
        with USER_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, dict) else DEFAULT_USERS.copy()
    except Exception:
        save_users(DEFAULT_USERS)
        return DEFAULT_USERS.copy()


def save_users(users):
    with USER_FILE.open("w", encoding="utf-8") as file:
        json.dump(users, file, ensure_ascii=False, indent=2)


def verify_user(account, password):
    users = load_users()
    record = users.get(normalize_account(account))
    return record is not None and record["password"] == password


def register_user(account, password, phone_answer, email_answer):
    account = normalize_account(account)
    phone_answer = phone_answer.strip()
    email_answer = normalize_email(email_answer)

    if not account:
        return False, "账号不能为空"
    if not password:
        return False, "密码不能为空"
    if not verify_phone(phone_answer):
        return False, "密保问题 1 必须填写 11 位手机号"
    if not verify_email(email_answer):
        return False, "密保问题 2 必须填写正确的邮箱地址"

    users = load_users()
    if account in users:
        return False, "该账号已存在"

    users[account] = {
        "password": password,
        "phone_answer": phone_answer,
        "email_answer": email_answer,
    }
    save_users(users)
    return True, "注册成功"


def verify_security_answers(account, phone_answer, email_answer):
    users = load_users()
    record = users.get(normalize_account(account))
    if record is None:
        return False, "账号不存在"

    phone_answer = phone_answer.strip()
    email_answer = normalize_email(email_answer)
    is_correct = (
        record["phone_answer"] == phone_answer
        and record["email_answer"] == email_answer
    )
    if not is_correct:
        return False, "密保答案错误"
    return True, "密保验证通过"


def reset_password(account, phone_answer, email_answer, new_password):
    account = normalize_account(account)
    if not new_password:
        return False, "新密码不能为空"

    verified, message = verify_security_answers(account, phone_answer, email_answer)
    if not verified:
        return False, message

    users = load_users()
    record = users[account]
    if record["password"] == new_password:
        return False, "新密码不能与旧密码相同"

    record["password"] = new_password
    save_users(users)
    return True, "密码重置成功"


def verify_file_data(code_instance):
    import SMIS_interface as ui

    try:
        with open("./cards.txt", "r", encoding="UTF-8") as exit_f:
            content = exit_f.read().strip()
            stu_list = ast.literal_eval(content) if content else []
            file_students = [SMIS_card.card(**stu) for stu in stu_list]

        # 退出前对比内存与文件内容，避免用户误丢未保存修改。
        if len(code_instance.cards_list) != len(file_students):
            need_save = True
        else:
            need_save = False
            for i, memory_student in enumerate(code_instance.cards_list):
                file_student = file_students[i]
                if (
                    memory_student.name != file_student.name
                    or memory_student.tel != file_student.tel
                    or memory_student.age != file_student.age
                    or memory_student.email != file_student.email
                    or memory_student.nums != file_student.nums
                ):
                    need_save = True
                    break

        if need_save:
            answer = ui.prompt("文件尚未保存，是否保存文件？(Y/N)").strip().lower()
            if answer == "y":
                code_instance.card_save()
    except Exception:
        if len(code_instance.cards_list) != 0:
            answer = ui.prompt("文件尚未保存，是否保存文件？(Y/N)").strip().lower()
            if answer == "y":
                code_instance.card_save()
    finally:
        ui.info("感谢使用本系统，期待下次再见")
        sys.exit()
