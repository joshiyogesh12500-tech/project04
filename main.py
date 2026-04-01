# import tkinter as tk
# from tkinter import messagebox
# import cv2
# import os
# import csv
# import numpy as np
# from PIL import Image
# import datetime
# from ultralytics import YOLO

# # ===== LOCAL PATHS (No XAMPP) =====
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# yolo_model_path = "yolov8n-face.pt" 

# # Saara data ab 'Data' naam ke folder mein save hoga
# data_path = os.path.join(BASE_DIR, "Data")
# training_path = os.path.join(data_path, "TrainingImage")
# label_path = os.path.join(data_path, "Model")
# attendance_path = os.path.join(data_path, "AttendanceReports")
# employee_file = os.path.join(data_path, "registered_employees.csv")

# # Folders create karna
# os.makedirs(training_path, exist_ok=True)
# os.makedirs(label_path, exist_ok=True)
# os.makedirs(attendance_path, exist_ok=True)

# class App:
#     def __init__(self, root):
#         self.root = root
#         self.root.title("YOLO Face Attendance System (Local)")
#         self.root.geometry("800x550")
#         self.root.configure(bg="#f0f0f0")

#         # Load YOLO Model
#         try:
#             self.detector = YOLO(yolo_model_path)
#         except Exception as e:
#             print(f"Model load error: {e}")

#         # UI Design
#         tk.Label(root, text="YOLOv8 Attendance System", font=("Arial", 22, "bold"), bg="#f0f0f0", fg="#333").pack(pady=20)

#         frame = tk.Frame(root, bg="#f0f0f0")
#         frame.pack(pady=10)

#         tk.Label(frame, text="Enter ID:", font=("Arial", 12), bg="#f0f0f0").grid(row=0, column=0, padx=10, pady=10)
#         self.id = tk.Entry(frame, width=20, font=("Arial", 12))
#         self.id.grid(row=0, column=1, padx=10, pady=10)

#         tk.Label(frame, text="Enter Name:", font=("Arial", 12), bg="#f0f0f0").grid(row=1, column=0, padx=10, pady=10)
#         self.name = tk.Entry(frame, width=20, font=("Arial", 12))
#         self.name.grid(row=1, column=1, padx=10, pady=10)

#         btn_frame = tk.Frame(root, bg="#f0f0f0")
#         btn_frame.pack(pady=20)

#         # Buttons
#         tk.Button(btn_frame, text="1. Capture Images", command=self.capture, width=20, bg="#2196F3", fg="white", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10, pady=10)
#         tk.Button(btn_frame, text="2. Train System", command=self.train, width=20, bg="#4CAF50", fg="white", font=("Arial", 10, "bold")).grid(row=0, column=1, padx=10, pady=10)
#         tk.Button(btn_frame, text="3. Track Attendance", command=self.track, width=43, bg="#FF9800", fg="white", font=("Arial", 12, "bold")).grid(row=1, column=0, columnspan=2, pady=20)

#     # ===== STEP 1: CAPTURE =====
#     def capture(self):
#         Id, name = self.id.get(), self.name.get()
#         if not Id or not name:
#             messagebox.showerror("Error", "Please enter both ID and Name")
#             return

#         cam = cv2.VideoCapture(0)
#         count = 0
#         while True:
#             ret, img = cam.read()
#             results = self.detector(img, stream=True, verbose=False)
            
#             for r in results:
#                 for box in r.boxes:
#                     x1, y1, x2, y2 = map(int, box.xyxy[0])
#                     count += 1
#                     face = img[y1:y2, x1:x2]
#                     if face.size > 0:
#                         gray_face = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
#                         cv2.imwrite(os.path.join(training_path, f"{Id}_{count}.jpg"), gray_face)
                    
#                     cv2.rectangle(img, (x1, y1), (x2, y2), (255, 0, 0), 2)
#                     cv2.putText(img, f"Captured: {count}/60", (x1, y1-10), 1, 1, (255,0,0), 2)

#             cv2.imshow("Registration - Press 'q' to Cancel", img)
#             if cv2.waitKey(1) == ord('q') or count >= 60: break

#         cam.release()
#         cv2.destroyAllWindows()

#         # Local CSV mein save karna
#         file_exists = os.path.isfile(employee_file)
#         with open(employee_file, 'a', newline='') as f:
#             writer = csv.writer(f)
#             if not file_exists: writer.writerow(["ID", "Name"])
#             writer.writerow([Id, name])
            
#         messagebox.showinfo("Success", f"Images captured and ID {Id} registered locally.")

#     # ===== STEP 2: TRAIN =====
#     def train(self):
#         recognizer = cv2.face.LBPHFaceRecognizer_create()
#         faces, ids = [], []
        
#         if not os.listdir(training_path):
#             messagebox.showwarning("Warning", "No images found to train!")
#             return

#         for img_name in os.listdir(training_path):
#             path = os.path.join(training_path, img_name)
#             pil_img = Image.open(path).convert('L')
#             faces.append(np.array(pil_img, 'uint8'))
#             ids.append(int(img_name.split("_")[0]))
        
#         recognizer.train(faces, np.array(ids))
#         recognizer.save(os.path.join(label_path, "Trainer.yml"))
#         messagebox.showinfo("Success", "Model trained successfully!")

#     # ===== STEP 3: TRACK =====
#     def track(self):
#         trainer_path = os.path.join(label_path, "Trainer.yml")
#         if not os.path.exists(trainer_path):
#             messagebox.showerror("Error", "Trainer file not found! Please train the system first.")
#             return

#         recognizer = cv2.face.LBPHFaceRecognizer_create()
#         recognizer.read(trainer_path)
        
#         users = {}
#         if os.path.exists(employee_file):
#             with open(employee_file, 'r') as f:
#                 reader = csv.reader(f); next(reader)
#                 for row in reader: users[int(row[0])] = row[1]

#         cam = cv2.VideoCapture(0)
#         today = str(datetime.date.today())
#         report_file = os.path.join(attendance_path, f"Attendance_{today}.csv")
#         marked = set()

#         while True:
#             ret, img = cam.read()
#             gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
#             results = self.detector(img, stream=True, verbose=False)

#             for r in results:
#                 for box in r.boxes:
#                     x1, y1, x2, y2 = map(int, box.xyxy[0])
#                     # LBPH Prediction
#                     try:
#                         Id, conf = recognizer.predict(gray[y1:y2, x1:x2])
#                         if conf < 55:
#                             name = users.get(Id, "Unknown")
#                             color = (0, 255, 0)
#                             if Id not in marked and name != "Unknown":
#                                 marked.add(Id)
#                                 self.log_attendance(report_file, Id, name)
#                         else:
#                             name = "Unknown"
#                             color = (0, 0, 255)
#                     except:
#                         name, color = "Error", (0,0,255)

#                     cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
#                     cv2.putText(img, f"{name}", (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

#             cv2.imshow("Attendance Tracker - Press 'q' to Exit", img)
#             if cv2.waitKey(1) == ord('q'): break
        
#         cam.release()
#         cv2.destroyAllWindows()

#     def log_attendance(self, file, Id, name):
#         now = datetime.datetime.now()
#         file_exists = os.path.isfile(file)
#         with open(file, 'a', newline='') as f:
#             writer = csv.writer(f)
#             if not file_exists: writer.writerow(["ID", "Name", "Date", "Time"])
#             writer.writerow([Id, name, now.strftime('%Y-%m-%d'), now.strftime('%H:%M:%S')])

# if __name__ == "__main__":
#     root = tk.Tk()
#     app = App(root)
#     root.mainloop()
# import tkinter as tk
# from tkinter import messagebox
# import cv2
# import os
# import csv
# import numpy as np
# from PIL import Image
# import datetime
# from ultralytics import YOLO

# # ===== LOCAL PATHS =====
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# yolo_model_path = "yolov8n-face.pt" 

# data_path = os.path.join(BASE_DIR, "Data")
# training_path = os.path.join(data_path, "TrainingImage")
# label_path = os.path.join(data_path, "Model")
# attendance_path = os.path.join(data_path, "AttendanceReports")
# employee_file = os.path.join(data_path, "registered_employees.csv")

# # Create Directories
# os.makedirs(training_path, exist_ok=True)
# os.makedirs(label_path, exist_ok=True)
# os.makedirs(attendance_path, exist_ok=True)

# class App:
#     def __init__(self, root):
#         self.root = root
#         self.root.title("YOLO Face Attendance System")
#         self.root.geometry("800x550")
#         self.root.configure(bg="#f0f0f0")

#         # --- YOLO MODEL LOADING ---
#         print("Starting YOLO Model Loading...")
#         try:
#             # Agar file nahi hai toh ye internet se download karega
#             self.detector = YOLO(yolo_model_path)
#             print("Model Loaded Successfully!")
#         except Exception as e:
#             messagebox.showerror("Model Error", f"YOLO model load nahi ho paya.\nCheck Internet or file path.\nError: {e}")
#             self.root.destroy()
#             return

#         # UI Design
#         tk.Label(root, text="YOLOv8 Attendance System", font=("Arial", 22, "bold"), bg="#f0f0f0", fg="#333").pack(pady=20)

#         frame = tk.Frame(root, bg="#f0f0f0")
#         frame.pack(pady=10)

#         tk.Label(frame, text="Enter ID:", font=("Arial", 12), bg="#f0f0f0").grid(row=0, column=0, padx=10, pady=10)
#         self.id = tk.Entry(frame, width=20, font=("Arial", 12))
#         self.id.grid(row=0, column=1, padx=10, pady=10)

#         tk.Label(frame, text="Enter Name:", font=("Arial", 12), bg="#f0f0f0").grid(row=1, column=0, padx=10, pady=10)
#         self.name = tk.Entry(frame, width=20, font=("Arial", 12))
#         self.name.grid(row=1, column=1, padx=10, pady=10)

#         btn_frame = tk.Frame(root, bg="#f0f0f0")
#         btn_frame.pack(pady=20)

#         tk.Button(btn_frame, text="1. Capture Images", command=self.capture, width=20, bg="#2196F3", fg="white", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10, pady=10)
#         tk.Button(btn_frame, text="2. Train System", command=self.train, width=20, bg="#4CAF50", fg="white", font=("Arial", 10, "bold")).grid(row=0, column=1, padx=10, pady=10)
#         tk.Button(btn_frame, text="3. Track Attendance", command=self.track, width=43, bg="#FF9800", fg="white", font=("Arial", 12, "bold")).grid(row=1, column=0, columnspan=2, pady=20)

#     def capture(self):
#         Id, name = self.id.get(), self.name.get()
#         if not Id or not name:
#             messagebox.showerror("Error", "ID aur Name dono bhariye!")
#             return

#         cam = cv2.VideoCapture(0)
#         count = 0
#         while True:
#             ret, img = cam.read()
#             if not ret: break
            
#             # YOLO Detection
#             results = self.detector(img, stream=True, verbose=False)
            
#             for r in results:
#                 for box in r.boxes:
#                     x1, y1, x2, y2 = map(int, box.xyxy[0])
#                     count += 1
                    
#                     face = img[y1:y2, x1:x2]
#                     if face.size > 0:
#                         gray_face = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
#                         cv2.imwrite(os.path.join(training_path, f"{Id}_{count}.jpg"), gray_face)
                    
#                     cv2.rectangle(img, (x1, y1), (x2, y2), (255, 0, 0), 2)
#                     cv2.putText(img, f"Captured: {count}/60", (x1, y1-10), 1, 1, (255,0,0), 2)

#             cv2.imshow("YOLO Capturing - Press 'q' to Cancel", img)
#             if cv2.waitKey(1) == ord('q') or count >= 60: break

#         cam.release()
#         cv2.destroyAllWindows()

#         file_exists = os.path.isfile(employee_file)
#         with open(employee_file, 'a', newline='') as f:
#             writer = csv.writer(f)
#             if not file_exists: writer.writerow(["ID", "Name"])
#             writer.writerow([Id, name])
            
#         messagebox.showinfo("Success", f"{name} register ho gaya!")

#     def train(self):
#         recognizer = cv2.face.LBPHFaceRecognizer_create()
#         faces, ids = [], []
        
#         if not os.listdir(training_path):
#             messagebox.showwarning("Warning", "Images nahi mili!")
#             return

#         for img_name in os.listdir(training_path):
#             path = os.path.join(training_path, img_name)
#             pil_img = Image.open(path).convert('L')
#             faces.append(np.array(pil_img, 'uint8'))
#             ids.append(int(img_name.split("_")[0]))
        
#         recognizer.train(faces, np.array(ids))
#         recognizer.save(os.path.join(label_path, "Trainer.yml"))
#         messagebox.showinfo("Success", "Model Train ho gaya!")

#     def track(self):
#         trainer_path = os.path.join(label_path, "Trainer.yml")
#         if not os.path.exists(trainer_path):
#             messagebox.showerror("Error", "Pehle 'Train System' button dabaiye!")
#             return

#         recognizer = cv2.face.LBPHFaceRecognizer_create()
#         recognizer.read(trainer_path)
        
#         users = {}
#         if os.path.exists(employee_file):
#             with open(employee_file, 'r') as f:
#                 reader = csv.reader(f); next(reader)
#                 for row in reader: users[int(row[0])] = row[1]

#         cam = cv2.VideoCapture(0)
#         today = str(datetime.date.today())
#         report_file = os.path.join(attendance_path, f"Attendance_{today}.csv")
#         marked = set()

#         while True:
#             ret, img = cam.read()
#             if not ret: break
#             gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
#             results = self.detector(img, stream=True, verbose=False)

#             for r in results:
#                 for box in r.boxes:
#                     x1, y1, x2, y2 = map(int, box.xyxy[0])
                    
#                     try:
#                         # Crop and Recognize
#                         Id, conf = recognizer.predict(gray[y1:y2, x1:x2])
#                         if conf < 55:
#                             name = users.get(Id, "Unknown")
#                             color = (0, 255, 0)
#                             if Id not in marked and name != "Unknown":
#                                 marked.add(Id)
#                                 self.log_attendance(report_file, Id, name)
#                         else:
#                             name, color = "Unknown", (0, 0, 255)
#                     except:
#                         name, color = "Searching...", (0, 255, 255)

#                     cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
#                     cv2.putText(img, f"{name}", (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

#             cv2.imshow("YOLO Attendance Tracker", img)
#             if cv2.waitKey(1) == ord('q'): break
        
#         cam.release()
#         cv2.destroyAllWindows()

#     def log_attendance(self, file, Id, name):
#         now = datetime.datetime.now()
#         file_exists = os.path.isfile(file)
#         with open(file, 'a', newline='') as f:
#             writer = csv.writer(f)
#             if not file_exists: writer.writerow(["ID", "Name", "Date", "Time"])
#             writer.writerow([Id, name, now.strftime('%Y-%m-%d'), now.strftime('%H:%M:%S')])

# if __name__ == "__main__":
#     root = tk.Tk()
#     app = App(root)
#     root.mainloop()
import tkinter as tk
from tkinter import messagebox
import cv2
import os
import csv
import numpy as np
from PIL import Image
import datetime
from ultralytics import YOLO

# ===== PATHS =====
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Standard YOLOv8 model use kar rahe hain jo easily download ho jata hai
yolo_model_path = "yolov8n.pt" 

data_path = os.path.join(BASE_DIR, "Data")
training_path = os.path.join(data_path, "TrainingImage")
label_path = os.path.join(data_path, "Model")
attendance_path = os.path.join(data_path, "AttendanceReports")
employee_file = os.path.join(data_path, "registered_employees.csv")

os.makedirs(training_path, exist_ok=True)
os.makedirs(label_path, exist_ok=True)
os.makedirs(attendance_path, exist_ok=True)

class App:
    def __init__(self, root):
        # ...existing code...
        tk.Button(root, text="Download Attendance CSV", command=self.download_csv, bg="#8338ec", fg="white", font=("Segoe UI", 12, "bold"), width=28, height=2, bd=0, activebackground="#e0e1dd").pack(pady=10)

    def download_csv(self):
        import glob
        from tkinter import filedialog
        # Find latest attendance CSV
        files = glob.glob(os.path.join(attendance_path, "Attendance_*.csv"))
        if not files:
            messagebox.showinfo("No File", "No attendance CSV found.")
            return
        latest = max(files, key=os.path.getctime)
        # Ask user where to save
        save_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")], initialfile=os.path.basename(latest))
        if save_path:
            import shutil
            shutil.copy(latest, save_path)
            messagebox.showinfo("Downloaded", f"Saved to {save_path}")
    def __init__(self, root):
        self.root = root
        self.root.title("YOLO Attendance System")
        self.root.geometry("900x600")
        self.root.configure(bg="#f7f7fa")

        # Model Loading with error handling
        print("YOLO Model Load ho raha hai...")
        try:
            self.detector = YOLO(yolo_model_path)
            print("Model Ready!")
        except Exception as e:
            messagebox.showerror("Error", f"Model nahi mila. Internet check karein.\n{e}")
            self.root.destroy()

        # Heading
        tk.Label(root, text="YOLOv8 Face Attendance System", font=("Segoe UI", 28, "bold"), bg="#f7f7fa", fg="#22223b").pack(pady=30)

        # Input Frame
        frame = tk.Frame(root, bg="#f7f7fa")
        frame.pack(pady=20)

        tk.Label(frame, text="ID", font=("Segoe UI", 14), bg="#f7f7fa", fg="#4a4e69").grid(row=0, column=0, padx=15, pady=12, sticky="e")
        self.id = tk.Entry(frame, width=28, font=("Segoe UI", 13), relief="solid", bd=1)
        self.id.grid(row=0, column=1, padx=15, pady=12)

        tk.Label(frame, text="Name", font=("Segoe UI", 14), bg="#f7f7fa", fg="#4a4e69").grid(row=1, column=0, padx=15, pady=12, sticky="e")
        self.name = tk.Entry(frame, width=28, font=("Segoe UI", 13), relief="solid", bd=1)
        self.name.grid(row=1, column=1, padx=15, pady=12)

        # Button Frame
        btn_frame = tk.Frame(root, bg="#f7f7fa")
        btn_frame.pack(pady=35)

        style = {"font": ("Segoe UI", 13, "bold"), "width": 22, "height": 2, "bd": 0, "activebackground": "#e0e1dd"}
        tk.Button(btn_frame, text="Capture (YOLO)", command=self.capture, bg="#3a86ff", fg="white", **style).grid(row=0, column=0, padx=18, pady=10)
        tk.Button(btn_frame, text="Train Model", command=self.train, bg="#06d6a0", fg="white", **style).grid(row=0, column=1, padx=18, pady=10)
        tk.Button(btn_frame, text="Track Attendance", command=self.track, bg="#ffbe0b", fg="#22223b", **style).grid(row=1, column=0, columnspan=2, pady=18)

        # Footer
        tk.Label(root, text="by GitHub Copilot", font=("Segoe UI", 10), bg="#f7f7fa", fg="#adb5bd").pack(side="bottom", pady=10)

    def capture(self):
        Id, name = self.id.get(), self.name.get()
        cam = cv2.VideoCapture(0)
        count = 0
        while True:
            ret, img = cam.read()
            # Sirf person (class 0) detect karna
            results = self.detector.predict(img, classes=[0], verbose=False)
            for r in results:
                for box in r.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    count += 1
                    face = img[y1:y2, x1:x2]
                    if face.size > 0:
                        gray = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
                        cv2.imwrite(os.path.join(training_path, f"{Id}_{count}.jpg"), gray)
                    cv2.rectangle(img, (x1, y1), (x2, y2), (255, 0, 0), 2)
            
            cv2.imshow("Capture", img)
            if cv2.waitKey(1) == ord('q') or count >= 50: break
        
        cam.release()
        cv2.destroyAllWindows()
        
        # Save Employee Info
        with open(employee_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([Id, name])
        messagebox.showinfo("Done", "Images Saved!")

    def train(self):
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        faces, ids = [], []
        for img_name in os.listdir(training_path):
            path = os.path.join(training_path, img_name)
            gray_img = np.array(Image.open(path).convert('L'), 'uint8')
            faces.append(gray_img)
            ids.append(int(img_name.split("_")[0]))
        
        recognizer.train(faces, np.array(ids))
        recognizer.save(os.path.join(label_path, "Trainer.yml"))
        messagebox.showinfo("Success", "Training Complete!")

    def track(self):
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(os.path.join(label_path, "Trainer.yml"))
        
        # Load names
        users = {}
        with open(employee_file, 'r') as f:
            reader = csv.reader(f)
            for row in reader: users[int(row[0])] = row[1]

        cam = cv2.VideoCapture(0)
        while True:
            ret, img = cam.read()
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            results = self.detector.predict(img, classes=[0], verbose=False)

            for r in results:
                for box in r.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    Id, conf = recognizer.predict(gray[y1:y2, x1:x2])
                    
                    name = users.get(Id, "Unknown") if conf < 70 else "Unknown"
                    color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                    
                    cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(img, name, (x1, y1-10), 1, 1.5, color, 2)

            cv2.imshow("Attendance", img)
            if cv2.waitKey(1) == ord('q'): break
        
        cam.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()


