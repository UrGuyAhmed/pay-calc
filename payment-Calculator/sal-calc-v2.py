#!/user/bin/env python3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

PAYMENT_TIERS = [2000, 1000, 500, 200, 100, 50]


def create_payment_entries():
	root = tk.Tk()
	root.title("حساب دفعات الطلاب")

	mainframe = ttk.Frame(root, padding=10)
	mainframe.grid(row=0, column=0, sticky="nsew")

	global tier_vars, exempt_var, cut1_var, cut2_var, total_var, per_person_var, cut1_amt_var, cut2_amt_var, total_students_input_var, num_classes_var
	tier_vars = []

	for i, amount in enumerate(PAYMENT_TIERS):
		ttk.Label(mainframe, text=f"عدد الطلاب الذين دفعوا {amount}:").grid(row=i, column=0, sticky="w", padx=5, pady=2)
		count_var = tk.StringVar(master=root)
		class_var = tk.StringVar(master=root)
		tier_vars.append((amount, count_var, class_var))
		tk.Entry(mainframe, textvariable=count_var, width=10).grid(row=i, column=1, sticky="w", padx=5, pady=2)
		ttk.Label(mainframe, text="اسم الصف:").grid(row=i, column=2, sticky="w", padx=5, pady=2)
		tk.Entry(mainframe, textvariable=class_var, width=15).grid(row=i, column=3, sticky="w", padx=5, pady=2)

	ttk.Label(mainframe, text="عدد الطلاب المعفيين:").grid(row=len(PAYMENT_TIERS), column=0, sticky="w", padx=5, pady=2)
	exempt_var = tk.StringVar(master=root)
	tk.Entry(mainframe, textvariable=exempt_var, width=10).grid(row=len(PAYMENT_TIERS), column=1, sticky="w", padx=5, pady=2)

	ttk.Label(mainframe, text="نسبة الخصم أ:").grid(row=len(PAYMENT_TIERS) + 1, column=0, sticky="w", padx=5, pady=2)
	cut1_var = tk.StringVar(master=root, value="30")
	tk.Entry(mainframe, textvariable=cut1_var, width=6).grid(row=len(PAYMENT_TIERS) + 1, column=1, sticky="w", padx=5, pady=2)
	ttk.Label(mainframe, text="نسبة الخصم ب:").grid(row=len(PAYMENT_TIERS) + 1, column=2, sticky="w", padx=5, pady=2)
	cut2_var = tk.StringVar(master=root, value="70")
	tk.Entry(mainframe, textvariable=cut2_var, width=6).grid(row=len(PAYMENT_TIERS) + 1, column=3, sticky="w", padx=5, pady=2)

	# optional overall counts
	ttk.Label(mainframe, text="إجمالي عدد الطلاب (اختياري):").grid(row=len(PAYMENT_TIERS) + 2, column=0, sticky="w", padx=5, pady=2)
	total_students_input_var = tk.StringVar(master=root)
	tk.Entry(mainframe, textvariable=total_students_input_var, width=10).grid(row=len(PAYMENT_TIERS) + 2, column=1, sticky="w", padx=5, pady=2)

	ttk.Label(mainframe, text="عدد الصفوف:").grid(row=len(PAYMENT_TIERS) + 2, column=2, sticky="w", padx=5, pady=2)
	num_classes_var = tk.StringVar(master=root)
	tk.Entry(mainframe, textvariable=num_classes_var, width=6).grid(row=len(PAYMENT_TIERS) + 2, column=3, sticky="w", padx=5, pady=2)

	calc_btn = ttk.Button(mainframe, text="احسب", command=calculate)
	calc_btn.grid(row=len(PAYMENT_TIERS) + 3, column=0, pady=10, sticky="w")

	save_btn = ttk.Button(mainframe, text="حفظ في ملف", command=save_to_file)
	save_btn.grid(row=len(PAYMENT_TIERS) + 3, column=1, padx=5, pady=10, sticky="w")

	total_var = tk.StringVar(master=root)
	per_person_var = tk.StringVar(master=root)
	cut1_amt_var = tk.StringVar(master=root)
	cut2_amt_var = tk.StringVar(master=root)

	ttk.Label(mainframe, text="الإجمالي:").grid(row=len(PAYMENT_TIERS) + 3, column=0, sticky="e", padx=5)
	ttk.Label(mainframe, textvariable=total_var).grid(row=len(PAYMENT_TIERS) + 3, column=1, sticky="w", padx=5)
	ttk.Label(mainframe, text="المبلغ لكل طالب بعد الخصومات:").grid(row=len(PAYMENT_TIERS) + 4, column=0, sticky="e", padx=5)
	ttk.Label(mainframe, textvariable=per_person_var).grid(row=len(PAYMENT_TIERS) + 4, column=1, sticky="w", padx=5)

	ttk.Label(mainframe, text="مبلغ الخصم أ:").grid(row=len(PAYMENT_TIERS) + 5, column=0, sticky="e", padx=5)
	ttk.Label(mainframe, textvariable=cut1_amt_var).grid(row=len(PAYMENT_TIERS) + 5, column=1, sticky="w", padx=5)
	ttk.Label(mainframe, text="مبلغ الخصم ب:").grid(row=len(PAYMENT_TIERS) + 6, column=0, sticky="e", padx=5)
	ttk.Label(mainframe, textvariable=cut2_amt_var).grid(row=len(PAYMENT_TIERS) + 6, column=1, sticky="w", padx=5)

	root.columnconfigure(0, weight=1)
	root.rowconfigure(0, weight=1)
	mainframe.columnconfigure(1, weight=1)

	return root


def calculate():
	"""Calculate totals and cuts from the tiered payments."""
	try:
		total_paying_students = 0
		total_amount = 0
		for amount, count_var, class_var in tier_vars:
			count = int(count_var.get()) if count_var.get() else 0
			if count < 0:
				raise ValueError
			total_paying_students += count
			total_amount += count * amount

		if total_paying_students == 0:
			messagebox.showwarning("لا توجد بيانات", "أدخل عدد الطلاب الذين دفعوا على الأقل")
			return

		cut1_pct = float(cut1_var.get()) / 100
		cut2_pct = float(cut2_var.get()) / 100
		cut1_amt = total_amount * cut1_pct
		cut2_amt = total_amount * cut2_pct
		remaining = total_amount - cut1_amt - cut2_amt
		per_paying_remaining = remaining / total_paying_students if total_paying_students > 0 else 0

		total_var.set(f"{total_amount:.2f}")
		per_person_var.set(f"{per_paying_remaining:.2f}")
		cut1_amt_var.set(f"{cut1_amt:.2f}")
		cut2_amt_var.set(f"{cut2_amt:.2f}")
	except ValueError:
		messagebox.showerror("خطأ", "أدخل أرقاماً صحيحة لكل الحقول")


def save_to_file():
	if not total_var.get():
		messagebox.showinfo("لا يوجد شيء للحفظ", "لا توجد نتائج لحفظ. قم بالضغط على احسب أولاً.")
		return

	fname = filedialog.asksaveasfilename(defaultextension=".txt",
							 filetypes=[("ملفات نصية", "*.txt"), ("كل الملفات", "*.*")])
	if not fname:
		return
	try:
		with open(fname, "w", encoding="utf-8") as f:
			f.write("ملخص الدفعات\n\n")
			for amount, count_var, class_var in tier_vars:
				class_name = class_var.get() or "-"
				f.write(f"الطلاب الذين دفعوا {amount}: {count_var.get()}، اسم الصف: {class_name}\n")
			exempt_count = exempt_var.get() or "0"
			f.write(f"الطلاب المعفيين: {exempt_count}\n\n")
			# write optional totals entered by the user
			user_total = total_students_input_var.get() or ""
			f.write(f"إجمالي عدد الطلاب المدخل: {user_total}\n")
			num_classes = num_classes_var.get() or ""
			f.write(f"عدد الصفوف: {num_classes}\n\n")
			f.write(f"الإجمالي: {total_var.get()}\n")
			f.write(f"المبلغ لكل طالب بعد الخصومات: {per_person_var.get()}\n")
			f.write(f"مبلغ الخصم أ ({cut1_var.get()}%): {cut1_amt_var.get()}\n")
			f.write(f"مبلغ الخصم ب ({cut2_var.get()}%): {cut2_amt_var.get()}\n")
		messagebox.showinfo("تم الحفظ", f"تم الحفظ إلى {fname}")
	except Exception as e:
		messagebox.showerror("خطأ في الحفظ", str(e))


def build_gui():
	"""Build and return the GUI root window."""
	return create_payment_entries()


if __name__ == "__main__":
	app = build_gui()
	app.mainloop()
