import SMIS_card
import SMIS_interface as ui
import SMIS_verify


class card_code:
    def __init__(self):
        self.cards_list = []

    def card_add(self):
        ui.clear_screen()
        ui.print_banner()
        ui.print_panel(
            "新增学生信息",
            [
                "请按以下顺序输入：姓名 电话 年龄 邮箱 学号",
                "字段之间用空格分隔",
                "示例：张三 13800138000 20 zhangsan@email.com 2023001",
            ],
        )

        while True:
            try:
                student_data = ui.prompt("学生信息").split()
                if len(student_data) != 5:
                    raise ValueError("请输入完整的 5 项信息")
                if not SMIS_verify.verify_phone(student_data[1]):
                    ui.error("电话号码格式错误，请输入 11 位手机号")
                    continue
                cd = SMIS_card.card(*student_data)
            except ValueError as exc:
                ui.error(str(exc))
                continue
            except Exception as exc:
                ui.error(f"输入错误：{exc}")
                continue

            while True:
                ui.info("请确认学生信息")
                ui.show_student(cd)
                ui.print_panel("确认操作", ["1. 确认保存", "2. 重新修改"], tone="accent")
                choice = ui.prompt("请输入选项").strip()

                if choice == "1":
                    if any(stu.nums == cd.nums for stu in self.cards_list):
                        ui.error("该学号已存在，请重新录入")
                        break
                    self.cards_list.append(cd)
                    ui.success("学生信息新增成功")
                    return

                if choice == "2":
                    self.main_update(cd)
                    continue

                ui.warning("请输入 1 或 2")

    def card_list(self):
        ui.clear_screen()
        ui.print_banner()

        if not self.cards_list:
            ui.warning("当前没有学生信息，请先新增")
            return

        ui.print_panel("全部学生信息", [f"当前共有 {len(self.cards_list)} 名学生"])
        for index, student in enumerate(self.cards_list, start=1):
            ui.show_student(student, index=index)

    def card_search(self):
        ui.clear_screen()
        ui.print_banner()
        ui.print_panel("查询学生信息", ["请输入要查询的学生姓名"])

        search_name = ui.prompt("学生姓名").strip()
        matches = [stu for stu in self.cards_list if stu.name == search_name]

        if not matches:
            ui.warning("该学生不存在，请检查后重试")
            return

        ui.success(f"共找到 {len(matches)} 条记录")
        for index, student in enumerate(matches, start=1):
            ui.show_student(student, index=index)

    def card_del(self):
        ui.clear_screen()
        ui.print_banner()
        ui.print_panel("删除学生信息", ["请输入要删除的学生姓名"])

        del_name = ui.prompt("学生姓名").strip()
        matches = [stu for stu in self.cards_list if stu.name == del_name]

        if not matches:
            ui.warning("查无此人，请重新尝试")
            return

        if len(matches) == 1:
            self.cards_list.remove(matches[0])
            ui.success("删除成功")
            return

        ui.warning("找到多个同名学生，请输入学号进行删除")
        for index, student in enumerate(matches, start=1):
            ui.show_student(student, index=index)

        num = ui.prompt("请输入学号").strip()
        for student in matches:
            if student.nums == num:
                self.cards_list.remove(student)
                ui.success("删除成功")
                return

        ui.error("未找到对应学号，删除失败")

    def card_update(self):
        ui.clear_screen()
        ui.print_banner()
        ui.print_panel("修改学生信息", ["请输入要修改的学生姓名"])

        update_name = ui.prompt("学生姓名").strip()
        matches = [stu for stu in self.cards_list if stu.name == update_name]

        if not matches:
            ui.warning("查无此人，请重新尝试")
            return

        if len(matches) == 1:
            self.main_update(matches[0])
            return

        ui.warning("找到多个同名学生，请输入学号进行修改")
        for index, student in enumerate(matches, start=1):
            ui.show_student(student, index=index)

        num = ui.prompt("请输入学号").strip()
        for student in matches:
            if student.nums == num:
                self.main_update(student)
                return

        ui.error("未找到对应学号，修改失败")

    @staticmethod
    def main_update(stu):
        ui.clear_screen()
        ui.print_banner()
        ui.show_student(stu)
        ui.print_panel(
            "修改选项",
            [
                "1. 姓名",
                "2. 电话",
                "3. 年龄",
                "4. 邮箱",
                "5. 学号",
            ],
            tone="accent",
        )

        choice = ui.prompt("请选择要修改的字段").strip()

        if choice == "1":
            stu.name = ui.prompt("修改后的姓名").strip()
            ui.success("姓名修改成功")
        elif choice == "2":
            new_phone = ui.prompt("修改后的电话").strip()
            if not SMIS_verify.verify_phone(new_phone):
                ui.error("电话号码格式错误，修改失败")
            else:
                stu.tel = new_phone
                ui.success("电话修改成功")
        elif choice == "3":
            stu.age = ui.prompt("修改后的年龄").strip()
            ui.success("年龄修改成功")
        elif choice == "4":
            stu.email = ui.prompt("修改后的邮箱").strip()
            ui.success("邮箱修改成功")
        elif choice == "5":
            stu.nums = ui.prompt("修改后的学号").strip()
            ui.success("学号修改成功")
        else:
            ui.error("输入无效，修改失败")

    def card_load(self):
        try:
            with open("./cards.txt", "r", encoding="UTF-8") as load_f:
                content = load_f.read().strip()
                stu_list = eval(content) if content else []
                self.cards_list = [SMIS_card.card(**stu_dict) for stu_dict in stu_list]
        except Exception:
            with open("./cards.txt", "w", encoding="UTF-8") as load_f:
                load_f.write("")

    def card_save(self):
        with open("./cards.txt", "w", encoding="UTF-8") as save_file:
            stu_dict = [stu.__dict__ for stu in self.cards_list]
            save_file.write(str(stu_dict))
        ui.success("保存成功")
