import ctypes
import getpass
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata

from SMIS_verify import ensure_user_file, register_user, reset_password, verify_user


ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
RESET = "\033[0m"
PALETTE = {
    "title": "\033[38;5;45m",
    "accent": "\033[38;5;214m",
    "panel": "\033[38;5;81m",
    "line": "\033[38;5;39m",
    "text": "\033[38;5;255m",
    "muted": "\033[38;5;250m",
    "success": "\033[38;5;42m",
    "warning": "\033[38;5;220m",
    "error": "\033[38;5;196m",
    "info": "\033[38;5;51m",
}


def enable_ansi():
    if os.name != "nt":
        return

    try:
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass


def colorize(text, tone="text"):
    return f"{PALETTE.get(tone, PALETTE['text'])}{text}{RESET}"


def strip_ansi(text):
    return ANSI_RE.sub("", text)


def visual_width(text):
    width = 0
    for ch in strip_ansi(text):
        width += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return width


def pad_text(text, width):
    return text + " " * max(width - visual_width(text), 0)


def center_text(text, width):
    left = max((width - visual_width(text)) // 2, 0)
    return " " * left + text


def terminal_size():
    return shutil.get_terminal_size((100, 30))


def clear_screen():
    command = "cls" if os.name == "nt" else "clear"
    subprocess.run(command, shell=True, check=False)


def print_banner():
    enable_ansi()
    width = terminal_size().columns
    title = colorize("学生信息管理系统", "title")
    subtitle = colorize("Student Management Information System", "muted")
    tagline = colorize("Color CLI Edition", "accent")
    rule = colorize("=" * min(max(width - 16, 26), 72), "line")

    print()
    print(center_text(title, width))
    print(center_text(subtitle, width))
    print(center_text(tagline, width))
    print()
    print(center_text(rule, width))
    print()


def print_panel(title, lines, tone="panel"):
    width = terminal_size().columns
    prepared_lines = [str(line) for line in lines] if lines else [""]
    longest = max([visual_width(title), *(visual_width(line) for line in prepared_lines)])
    max_width = max(width - 4, 20)
    min_width = min(46, max_width)
    box_width = min(max(longest + 4, min_width), max_width)
    inner_width = box_width - 4

    top = colorize("+" + "-" * (box_width - 2) + "+", tone)
    middle = colorize("+" + "-" * (box_width - 2) + "+", tone)
    bottom = colorize("+" + "-" * (box_width - 2) + "+", tone)

    print(center_text(top, width))
    print(
        center_text(
            f"{colorize('|', tone)} {pad_text(title, inner_width)} {colorize('|', tone)}",
            width,
        )
    )
    print(center_text(middle, width))
    for line in prepared_lines:
        print(
            center_text(
                f"{colorize('|', tone)} {pad_text(line, inner_width)} {colorize('|', tone)}",
                width,
            )
        )
    print(center_text(bottom, width))
    print()


def status(message, tone, label):
    print(colorize(f"[{label}] {message}", tone))


def info(message):
    status(message, "info", "信息")


def success(message):
    status(message, "success", "成功")


def warning(message):
    status(message, "warning", "提示")


def error(message):
    status(message, "error", "错误")


def prompt(label):
    enable_ansi()
    return input(colorize(f">> {label}: ", "accent"))


def password_prompt(label):
    enable_ansi()
    if not sys.stdin.isatty():
        return input(colorize(f">> {label}: ", "accent"))
    try:
        return getpass.getpass(colorize(f">> {label}: ", "accent"))
    except Exception:
        return input(colorize(f">> {label}: ", "accent"))


def wait_for_enter(message="按回车键继续"):
    input(colorize(f">> {message}", "muted"))


def show_student(student, index=None):
    title = f"学生信息 #{index}" if index is not None else "学生信息"
    lines = [
        f"姓名：{student.name}",
        f"电话：{student.tel}",
        f"年龄：{student.age}",
        f"邮箱：{student.email}",
        f"学号：{student.nums}",
    ]
    print_panel(title, lines, tone="panel")


def show_auth_menu():
    clear_screen()
    print_banner()
    print_panel(
        "身份认证",
        [
            "1. 登录",
            "2. 注册",
            "3. 忘记密码",
            "0. 退出程序",
        ],
        tone="panel",
    )


def handle_register():
    clear_screen()
    print_banner()
    print_panel(
        "注册账号",
        [
            "请依次填写账号、密码，以及两个密保问题答案。",
            "密保问题 1：你的手机号是多少",
            "密保问题 2：你的邮箱是多少",
        ],
        tone="panel",
    )

    account = prompt("新账号").strip()
    password = password_prompt("新密码")
    confirm_password = password_prompt("确认密码")
    phone_answer = prompt("密保问题 1 的答案").strip()
    email_answer = prompt("密保问题 2 的答案").strip()

    if password != confirm_password:
        error("两次输入的密码不一致")
        wait_for_enter()
        return

    created, message = register_user(account, password, phone_answer, email_answer)
    if created:
        success(message)
    else:
        error(message)
    wait_for_enter()


def handle_forgot_password():
    clear_screen()
    print_banner()
    print_panel(
        "忘记密码",
        [
            "请输入要找回的账号，并正确回答注册时填写的两个密保问题。",
            "密保问题 1：你的手机号是多少",
            "密保问题 2：你的邮箱是多少",
        ],
        tone="panel",
    )

    account = prompt("账号").strip()
    phone_answer = prompt("密保问题 1 的答案").strip()
    email_answer = prompt("密保问题 2 的答案").strip()
    new_password = password_prompt("新密码")
    confirm_password = password_prompt("确认新密码")

    if new_password != confirm_password:
        error("两次输入的新密码不一致")
        wait_for_enter()
        return

    reset_ok, message = reset_password(
        account,
        phone_answer,
        email_answer,
        new_password,
    )
    if reset_ok:
        success(message)
    else:
        error(message)
    wait_for_enter()


def handle_login():
    failed_attempts = 0

    while True:
        clear_screen()
        print_banner()
        print_panel(
            "登录",
            [
                "请输入账号和密码进入系统。",
                "密码错误超过 3 次后，每次需要等待 10 秒。",
                "密码错误超过 5 次后，程序会直接退出。",
            ],
            tone="panel",
        )

        account = prompt("账号").strip()
        password = password_prompt("密码")

        if verify_user(account, password):
            success("登录成功，正在进入系统")
            time.sleep(1)
            return True

        failed_attempts += 1
        error(f"账号或密码错误，当前已错误 {failed_attempts} 次")

        # 第 4、5 次输错后锁定 10 秒；第 6 次输错直接退出程序。
        if failed_attempts > 5:
            error("密码错误次数超过 5 次，程序将退出")
            raise SystemExit(0)

        if failed_attempts > 3:
            warning("已超过 3 次错误，请等待 10 秒后再试")
            time.sleep(10)


def start():
    enable_ansi()
    ensure_user_file()

    while True:
        show_auth_menu()
        choice = prompt("请选择操作").strip()

        if choice == "1":
            if handle_login():
                return
        elif choice == "2":
            handle_register()
        elif choice == "3":
            handle_forgot_password()
        elif choice == "0":
            info("程序已退出")
            raise SystemExit(0)
        else:
            error("输入有误，请重新选择")
            wait_for_enter()


def system_printer():
    clear_screen()
    print_banner()
    print_panel(
        "主菜单",
        [
            "1. 新增学生信息",
            "2. 显示全部学生信息",
            "3. 查询学生信息",
            "4. 删除学生信息",
            "5. 修改学生信息",
            "6. 保存学生信息",
            "0. 退出系统",
        ],
        tone="panel",
    )
    info("输入对应编号并回车")
