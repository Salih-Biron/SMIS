class card:
    def __init__(self, name, tel, age, email, nums):
        self.name = name
        self.age = age
        self.tel = tel
        self.email = email
        self.nums = nums

    def __str__(self):
        return (
            f"姓名: {self.name} | 电话: {self.tel} | 年龄: {self.age} | "
            f"邮箱: {self.email} | 学号: {self.nums}"
        )
