import customtkinter as ctk
import tkinter.messagebox as messagebox
import math

# 配置 customtkinter 全局主题和外观
ctk.set_appearance_mode("System")  # 随系统主题切换 (Dark/Light)
ctk.set_default_color_theme("blue") # 组件主色调

class BiddingApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("竞价最优售价计算器")
        self.geometry("450x650")
        self.resizable(False, False)

        # 标底价格配置
        self.product_prices = {
            "L型": 4000,
            "H型": 6000,
            "O型": 8000,
            "S型": 10000
        }

        self.setup_ui()

    def setup_ui(self):
        # 字体配置
        font_title = ctk.CTkFont(family="Microsoft YaHei", size=18, weight="bold")
        font_label = ctk.CTkFont(family="Microsoft YaHei", size=14)
        font_result = ctk.CTkFont(family="Microsoft YaHei", size=14, weight="bold")

        # ==================== 参数输入区 ====================
        input_frame = ctk.CTkFrame(self, corner_radius=10)
        input_frame.pack(pady=20, padx=20, fill="x")

        ctk.CTkLabel(input_frame, text="参数输入区", font=font_title).grid(row=0, column=0, columnspan=2, pady=(15, 15))

        # 1. 产品型号
        ctk.CTkLabel(input_frame, text="产品型号:", font=font_label).grid(row=1, column=0, padx=20, pady=10, sticky="w")
        self.product_var = ctk.StringVar(value="L型")
        self.product_menu = ctk.CTkComboBox(input_frame, values=list(self.product_prices.keys()), variable=self.product_var)
        self.product_menu.grid(row=1, column=1, padx=20, pady=10, sticky="e")

        # 2. 对手最终得分
        ctk.CTkLabel(input_frame, text="对手最终得分:", font=font_label).grid(row=2, column=0, padx=20, pady=10, sticky="w")
        self.entry_opp_score = ctk.CTkEntry(input_frame, placeholder_text="例如: 50")
        self.entry_opp_score.grid(row=2, column=1, padx=20, pady=10, sticky="e")

        # 3. 我方本期市场影响力得分
        ctk.CTkLabel(input_frame, text="市场影响力得分:", font=font_label).grid(row=3, column=0, padx=20, pady=10, sticky="w")
        self.entry_market_score = ctk.CTkEntry(input_frame, placeholder_text="例如: 52")
        self.entry_market_score.grid(row=3, column=1, padx=20, pady=10, sticky="e")

        # 4. 认证分
        ctk.CTkLabel(input_frame, text="认证分:", font=font_label).grid(row=4, column=0, padx=20, pady=10, sticky="w")
        self.entry_cert_score = ctk.CTkEntry(input_frame, placeholder_text="例如: 20")
        self.entry_cert_score.grid(row=4, column=1, padx=20, pady=10, sticky="e")

        # 5. 永久加分
        ctk.CTkLabel(input_frame, text="永久加分:", font=font_label).grid(row=5, column=0, padx=20, pady=10, sticky="w")
        self.entry_perm_score = ctk.CTkEntry(input_frame, placeholder_text="例如: 30")
        self.entry_perm_score.grid(row=5, column=1, padx=20, pady=10, sticky="e")

        # ==================== 计算按钮 ====================
        self.calc_button = ctk.CTkButton(self, text="计算最优报价", font=font_title, height=45, command=self.calculate_optimal_price)
        self.calc_button.pack(pady=10, padx=20, fill="x")

        # ==================== 结果输出区 ====================
        result_frame = ctk.CTkFrame(self, corner_radius=10, fg_color="transparent", border_width=2)
        result_frame.pack(pady=20, padx=20, fill="x")

        ctk.CTkLabel(result_frame, text="计算结果", font=font_title).grid(row=0, column=0, columnspan=2, pady=(15, 15))

        self.label_our_total = ctk.CTkLabel(result_frame, text="我方总分: -- 分", font=font_result)
        self.label_our_total.grid(row=1, column=0, columnspan=2, padx=20, pady=5, sticky="w")

        self.label_opt_price = ctk.CTkLabel(result_frame, text="最优售价: -- 元", font=font_result, text_color="#2FA572") # 绿色高亮
        self.label_opt_price.grid(row=2, column=0, columnspan=2, padx=20, pady=5, sticky="w")

        self.label_price_score = ctk.CTkLabel(result_frame, text="价格分: -- 分", font=font_result)
        self.label_price_score.grid(row=3, column=0, columnspan=2, padx=20, pady=5, sticky="w")

        self.label_our_final = ctk.CTkLabel(result_frame, text="我方最终得分: -- 分", font=font_result)
        self.label_our_final.grid(row=4, column=0, columnspan=2, padx=20, pady=(5, 15), sticky="w")

    def calculate_optimal_price(self):
        try:
            # 1. 获取并验证输入
            product = self.product_var.get()
            base_price = self.product_prices[product]
            step_size = base_price * 0.01

            opp_score = int(self.entry_opp_score.get())
            market_score = int(self.entry_market_score.get())
            cert_score = int(self.entry_cert_score.get())
            perm_score = int(self.entry_perm_score.get())

        except ValueError:
            messagebox.showerror("输入错误", "请确保所有的分数输入框中填写的都是有效的整数！")
            return

        # 2. 计算我方总分
        our_total_score = market_score + cert_score + perm_score

        # 3. 核心算法：反推价格分
        # 要保证：我方总分 + 价格分 > 对手得分  ==>  价格分 > 对手得分 - 我方总分
        # 由于所有分数和扣分规则都是整数，最低可承受的价格分 = 对手得分 - 我方总分 + 1
        min_allowed_price_score = opp_score - our_total_score + 1

        if min_allowed_price_score <= 0:
            # 允许溢价，扣分。扣分单位为 10分
            # 找到最大的 N，使得 -10 * N >= min_allowed_price_score
            # 即寻找能承受的最大扣分次数
            N = int(abs(min_allowed_price_score) // 10)
            price_score = -10 * N
            # 利益最大化售价：可以溢价 N 个步长，且逼近 N+1 个步长但减去 1 元
            optimal_price = base_price + (N + 1) * step_size - 1
        else:
            # 必须降价换分，加分。加分单位为 2分
            # 找到最小的 M，使得 2 * M >= min_allowed_price_score
            M = math.ceil(min_allowed_price_score / 2)
            price_score = 2 * M
            # 利益最大化售价：降价最少，恰好降 M 个步长
            optimal_price = base_price - M * step_size

        # 4. 计算我方最终得分
        our_final_score = our_total_score + price_score

        # 5. 更新 UI 显示
        self.label_our_total.configure(text=f"我方总分: {our_total_score} 分")
        self.label_opt_price.configure(text=f"最优售价: {int(optimal_price):,} 元")
        self.label_price_score.configure(text=f"价格分: {price_score} 分")
        self.label_our_final.configure(text=f"我方最终得分: {our_final_score} 分")


if __name__ == "__main__":
    app = BiddingApp()
    app.mainloop()
