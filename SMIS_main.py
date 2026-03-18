import SMIS_interface as ui
from SMIS_code import card_code
from SMIS_verify import verify_file_data


def main():
    ui.start()

    code = card_code()
    code.card_load()

    while True:
        ui.system_printer()
        choice = ui.prompt("请输入操作编号").strip()

        if choice == "1":
            code.card_add()
            ui.wait_for_enter()
        elif choice == "2":
            code.card_list()
            ui.wait_for_enter()
        elif choice == "3":
            code.card_search()
            ui.wait_for_enter()
        elif choice == "4":
            code.card_del()
            ui.wait_for_enter()
        elif choice == "5":
            code.card_update()
            ui.wait_for_enter()
        elif choice == "6":
            code.card_save()
            ui.wait_for_enter()
        elif choice == "0":
            verify_file_data(code)
        else:
            ui.error("输入有误，请重新输入")
            ui.wait_for_enter()


if __name__ == "__main__":
    main()
