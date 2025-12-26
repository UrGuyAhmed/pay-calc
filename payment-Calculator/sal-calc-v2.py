#!/user/bin/env python3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog


def create_payment_entries():
	root = tk.Tk()
	root.title("Student Payments Collector")

	mainframe = ttk.Frame(root, padding=10)
	mainframe.grid(row=0, column=0, sticky="nsew")

	ttk.Label(mainframe, text="Number of groups:").grid(row=0, column=0, sticky="w")
	global num_groups_entry
	num_groups_entry = ttk.Entry(mainframe, width=10)
	num_groups_entry.grid(row=0, column=1, sticky="w")
	create_groups_btn = ttk.Button(mainframe, text="Create groups", command=lambda: create_group_fields())
	create_groups_btn.grid(row=0, column=2, padx=5)

	global groups_frame
	groups_frame = ttk.Frame(mainframe)
	groups_frame.grid(row=1, column=0, columnspan=4, pady=10, sticky="w")

	ttk.Label(mainframe, text="Cut % A:").grid(row=2, column=0, sticky="w")
	global cut1_var, cut2_var
	cut1_var = tk.StringVar(master=root, value="30")
	cut2_var = tk.StringVar(master=root, value="70")
	ttk.Entry(mainframe, textvariable=cut1_var, width=6).grid(row=2, column=1, sticky="w")
	ttk.Label(mainframe, text="Cut % B:").grid(row=2, column=2, sticky="w")
	ttk.Entry(mainframe, textvariable=cut2_var, width=6).grid(row=2, column=3, sticky="w")

	global calc_btn
	calc_btn = ttk.Button(mainframe, text="Calculate", command=calculate, state="disabled")
	calc_btn.grid(row=3, column=0, pady=5, sticky="w")

	save_btn = ttk.Button(mainframe, text="Save to file", command=save_to_file)
	save_btn.grid(row=3, column=1, padx=5, pady=5, sticky="w")

	global total_var, per_person_var, cut1_amt_var, cut2_amt_var
	total_var = tk.StringVar(master=root)
	per_person_var = tk.StringVar(master=root)
	cut1_amt_var = tk.StringVar(master=root)
	cut2_amt_var = tk.StringVar(master=root)

	ttk.Label(mainframe, text="Total:").grid(row=4, column=0, sticky="e")
	ttk.Label(mainframe, textvariable=total_var).grid(row=4, column=1, sticky="w")
	ttk.Label(mainframe, textvariable=per_person_var).grid(row=5, column=1, sticky="w")

	ttk.Label(mainframe, text="Cut A amount:").grid(row=6, column=0, sticky="e")
	ttk.Label(mainframe, textvariable=cut1_amt_var).grid(row=6, column=1, sticky="w")
	ttk.Label(mainframe, text="Cut B amount:").grid(row=7, column=0, sticky="e")
	ttk.Label(mainframe, textvariable=cut2_amt_var).grid(row=7, column=1, sticky="w")

	root.columnconfigure(0, weight=1)
	root.rowconfigure(0, weight=1)
	mainframe.columnconfigure(1, weight=1)

	return root


def create_group_fields():
	"""Create entry fields for each group."""
	try:
		num_groups = int(num_groups_entry.get())
		if num_groups <= 0:
			messagebox.showerror("Error", "Enter a positive number of groups")
			return
		
		for widget in groups_frame.winfo_children():
			widget.destroy()
		
		global group_vars
		group_vars = []
		
		for i in range(num_groups):
			ttk.Label(groups_frame, text=f"Group {i+1} - People:").grid(row=i, column=0, sticky="w", padx=5, pady=2)
			people_var = tk.StringVar(master=groups_frame)
			group_vars.append({"people": people_var})
			ttk.Entry(groups_frame, textvariable=people_var, width=10).grid(row=i, column=1, sticky="w", padx=5, pady=2)
			
			ttk.Label(groups_frame, text="Amount:").grid(row=i, column=2, sticky="w", padx=5, pady=2)
			amount_var = tk.StringVar(master=groups_frame)
			group_vars[i]["amount"] = amount_var
			ttk.Entry(groups_frame, textvariable=amount_var, width=10).grid(row=i, column=3, sticky="w", padx=5, pady=2)
		
		calc_btn.config(state="normal")
	except ValueError:
		messagebox.showerror("Error", "Enter a valid number of groups")


def calculate():
	"""Calculate totals and cuts from all groups."""
	try:
		total_people = 0
		total_amount = 0
		group_details = []
		
		for group in group_vars:
			people = int(group["people"].get()) if group["people"].get() else 0
			per_person_amount = float(group["amount"].get()) if group["amount"].get() else 0
			
			if people > 0 and per_person_amount > 0:
				group_total = people * per_person_amount
				group_details.append({
					"people": people,
					"per_person": per_person_amount,
					"total": group_total
				})
				total_people += people
				total_amount += group_total
		
		if not group_details:
			messagebox.showwarning("No data", "Enter at least one group with people and amount")
			return
		
		cut1_pct = float(cut1_var.get()) / 100
		cut2_pct = float(cut2_var.get()) / 100
		cut1_amt = total_amount * cut1_pct
		cut2_amt = total_amount * cut2_pct
		remaining = total_amount - cut1_amt - cut2_amt
		per_person_remaining = remaining / total_people if total_people > 0 else 0
		
		total_var.set(f"{total_amount:.2f}")
		per_person_var.set(f"{per_person_remaining:.2f}")
		cut1_amt_var.set(f"{cut1_amt:.2f}")
		cut2_amt_var.set(f"{cut2_amt:.2f}")
	except ValueError:
		messagebox.showerror("Error", "Enter valid numbers for all groups")


def save_to_file():
	if not total_var.get():
		messagebox.showinfo("Nothing to save", "No results to save. Calculate first.")
		return 

	fname = filedialog.asksaveasfilename(defaultextension=".txt",
										 filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
	if not fname:
		return
	try:
		with open(fname, "w", encoding="utf-8") as f:
			f.write("Payment Summary\n\n")
			for i, group in enumerate(group_vars, 1):
				f.write(f"Group {i}: {group['people'].get()} people, {group['amount'].get()}\n")
			f.write(f"\nTotal amount: {total_var.get()}\n")
			f.write(f"Total people: {per_person_var.get()}\n")
			f.write(f"Cut A: {cut1_var.get()}% -> {cut1_amt_var.get()}\n")
			f.write(f"Cut B: {cut2_var.get()}% -> {cut2_amt_var.get()}\n")
		messagebox.showinfo("Saved", f"Saved to {fname}")
	except Exception as e:
		messagebox.showerror("Save error", str(e))


def build_gui():
	"""Build and return the GUI root window."""
	return create_payment_entries()


if __name__ == "__main__":
	app = build_gui()
	app.mainloop()