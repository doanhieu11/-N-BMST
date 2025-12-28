"""
MAIN.PY - MODULE CHÍNH
Hệ thống đánh giá bảo mật Face Unlock
"""

import cv2
import sys
from face_detector import FaceDetector
from face_recognizer import FaceRecognizer
from liveness_detector import LivenessDetector
from attack_simulator import AttackSimulator
from security_evaluator import SecurityEvaluator

class FaceUnlockSecuritySystem:
    """Hệ thống đánh giá bảo mật Face Unlock"""
    
    def __init__(self):
        print("=" * 60)
        print("HỆ THỐNG ĐÁNH GIÁ BẢO MẬT FACE UNLOCK")
        print("=" * 60)
        
        # Khởi tạo các module
        self.face_detector = FaceDetector()
        self.face_recognizer = FaceRecognizer()
        self.liveness_detector = LivenessDetector()
        self.attack_simulator = AttackSimulator()
        self.security_evaluator = SecurityEvaluator()
        
        print("Đã khởi tạo tất cả module")
    
    def show_menu(self):
        """Hiển thị menu chính"""
        print("\n" + "=" * 60)
        print("MENU CHÍNH")
        print("=" * 60)
        print("1. Đăng ký khuôn mặt mới")
        print("2. Xác thực khuôn mặt (Real-time)")
        print("3. Xác thực với Liveness Detection")
        print("4. Mô phỏng Print Attack (Ảnh in)")
        print("5. Mô phỏng Replay Attack (Video)")
        print("6. Mô phỏng Mask Attack (Ảnh che)")
        print("7. Chạy đánh giá bảo mật toàn diện")
        print("8. Xem báo cáo bảo mật")
        print("9. Xuất báo cáo ra file")
        print("0. Thoát")
        print("=" * 60)
    
    def register_face(self):
        """Đăng ký khuôn mặt mới"""
        print("\n>>> ĐĂNG KÝ KHUÔN MẶT MỚI")
        name = input("Nhập tên người dùng: ")
        
        print("\nHướng dẫn:")
        print("- Nhìn thẳng vào camera")
        print("- Đảm bảo ánh sáng đủ")
        print("- Nhấn SPACE để chụp (cần 5 ảnh)")
        print("- Nhấn ESC để hủy")
        
        success = self.face_recognizer.register_user(name, self.face_detector)
        
        if success:
            print(f"\n✓ Đăng ký thành công cho {name}")
        else:
            print("\n✗ Đăng ký thất bại")
    
    def authenticate_realtime(self):
        """Xác thực khuôn mặt real-time"""
        print("\n>>> XÁC THỰC KHUÔN MẶT REAL-TIME")
        print("Nhấn ESC để thoát")
        
        cap = cv2.VideoCapture(0)
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Phát hiện khuôn mặt
            faces = self.face_detector.detect_faces(frame)
            
            for (x, y, w, h) in faces:
                face_roi = frame[y:y+h, x:x+w]
                
                # Nhận dạng khuôn mặt
                start_time = cv2.getTickCount()
                name, confidence, match = self.face_recognizer.recognize(face_roi)
                end_time = cv2.getTickCount()
                
                auth_time = (end_time - start_time) / cv2.getTickFrequency() * 1000
                
                # Vẽ kết quả
                if match:
                    color = (0, 255, 0)  # Xanh lá - Thành công
                    text = f"{name} ({confidence:.2f})"
                    status = "ACCEPTED"
                else:
                    color = (0, 0, 255)  # Đỏ - Từ chối
                    text = "UNKNOWN"
                    status = "REJECTED"
                
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                cv2.putText(frame, text, (x, y-10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                cv2.putText(frame, f"{status} - {auth_time:.0f}ms", (x, y+h+20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            # Hiển thị thông tin
            cv2.putText(frame, "Nhan ESC de thoat", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow('Xac thuc khuon mat', frame)
            
            if cv2.waitKey(1) == 27:  # ESC
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def authenticate_with_liveness(self):
        """Xác thực với phát hiện liveness"""
        print("\n>>> XÁC THỰC VỚI LIVENESS DETECTION")
        print("Thực hiện theo hướng dẫn trên màn hình")
        print("Nhấn ESC để thoát")
        
        cap = cv2.VideoCapture(0)
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Phát hiện khuôn mặt
            faces = self.face_detector.detect_faces(frame)
            
            if len(faces) > 0:
                x, y, w, h = faces[0]
                face_roi = frame[y:y+h, x:x+w]
                
                # Kiểm tra liveness
                is_live, liveness_score, message = self.liveness_detector.check_liveness(
                    frame, (x, y, w, h)
                )
                
                # Nếu là người thật, thực hiện nhận dạng
                if is_live:
                    name, confidence, match = self.face_recognizer.recognize(face_roi)
                    
                    if match:
                        color = (0, 255, 0)
                        text = f"ACCEPTED: {name}"
                    else:
                        color = (0, 165, 255)
                        text = "REJECTED: Unknown"
                else:
                    color = (0, 0, 255)
                    text = "FAKE DETECTED"
                
                # Vẽ kết quả
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                cv2.putText(frame, text, (x, y-30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                cv2.putText(frame, message, (x, y-10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                cv2.putText(frame, f"Liveness: {liveness_score:.2f}", (x, y+h+20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            cv2.imshow('Xac thuc voi Liveness', frame)
            
            if cv2.waitKey(1) == 27:
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def simulate_print_attack(self):
        """Mô phỏng tấn công bằng ảnh in"""
        print("\n>>> MÔ PHỎNG PRINT ATTACK")
        print("Hướng dẫn: Đưa ảnh in khuôn mặt trước camera")
        
        results = self.attack_simulator.simulate_print_attack(
            self.face_detector,
            self.face_recognizer,
            self.liveness_detector
        )
        
        self.security_evaluator.record_attack_result('print_attack', results)
        print(f"\nĐã ghi nhận {len(results)} lần thử tấn công")
    
    def simulate_replay_attack(self):
        """Mô phỏng tấn công bằng video"""
        print("\n>>> MÔ PHỎNG REPLAY ATTACK")
        print("Hướng dẫn: Phát video khuôn mặt trên màn hình trước camera")
        
        results = self.attack_simulator.simulate_replay_attack(
            self.face_detector,
            self.face_recognizer,
            self.liveness_detector
        )
        
        self.security_evaluator.record_attack_result('replay_attack', results)
        print(f"\nĐã ghi nhận {len(results)} lần thử tấn công")
    
    def simulate_mask_attack(self):
        """Mô phỏng tấn công bằng mặt nạ"""
        print("\n>>> MÔ PHỎNG MASK ATTACK")
        print("Hướng dẫn: Sử dụng ảnh che mặt hoặc mặt nạ")
        
        results = self.attack_simulator.simulate_mask_attack(
            self.face_detector,
            self.face_recognizer,
            self.liveness_detector
        )
        
        self.security_evaluator.record_attack_result('mask_attack', results)
        print(f"\nĐã ghi nhận {len(results)} lần thử tấn công")
    
    def run_full_evaluation(self):
        """Chạy đánh giá bảo mật toàn diện"""
        print("\n>>> ĐÁNH GIÁ BẢO MẬT TOÀN DIỆN")
        print("\nBắt đầu thu thập dữ liệu...")
        
        # 1. Test với khuôn mặt thật
        print("\n[1/4] Test với khuôn mặt thật...")
        real_results = self.attack_simulator.test_real_face(
            self.face_detector,
            self.face_recognizer,
            self.liveness_detector,
            num_tests=10
        )
        self.security_evaluator.record_attack_result('real_face', real_results)
        
        # 2. Test Print Attack
        print("\n[2/4] Test Print Attack...")
        input("Chuẩn bị ảnh in và nhấn ENTER...")
        print_results = self.attack_simulator.simulate_print_attack(
            self.face_detector,
            self.face_recognizer,
            self.liveness_detector
        )
        self.security_evaluator.record_attack_result('print_attack', print_results)
        
        # 3. Test Replay Attack
        print("\n[3/4] Test Replay Attack...")
        input("Chuẩn bị video và nhấn ENTER...")
        replay_results = self.attack_simulator.simulate_replay_attack(
            self.face_detector,
            self.face_recognizer,
            self.liveness_detector
        )
        self.security_evaluator.record_attack_result('replay_attack', replay_results)
        
        # 4. Test Mask Attack
        print("\n[4/4] Test Mask Attack...")
        input("Chuẩn bị mặt nạ/ảnh che và nhấn ENTER...")
        mask_results = self.attack_simulator.simulate_mask_attack(
            self.face_detector,
            self.face_recognizer,
            self.liveness_detector
        )
        self.security_evaluator.record_attack_result('mask_attack', mask_results)
        
        print("\nHoàn thành đánh giá toàn diện")
    
    def show_security_report(self):
        """Hiển thị báo cáo bảo mật"""
        print("\n>>> BÁO CÁO BẢO MẬT")
        self.security_evaluator.print_report()
    
    def export_report(self):
        """Xuất báo cáo ra file"""
        print("\n>>> XUẤT BÁO CÁO")
        filename = self.security_evaluator.export_report()
        print(f"Đã xuất báo cáo ra file: {filename}")
    
    def run(self):
        """Chạy chương trình chính"""
        while True:
            self.show_menu()
            choice = input("\nNhập lựa chọn: ")
            
            try:
                if choice == '1':
                    self.register_face()
                elif choice == '2':
                    self.authenticate_realtime()
                elif choice == '3':
                    self.authenticate_with_liveness()
                elif choice == '4':
                    self.simulate_print_attack()
                elif choice == '5':
                    self.simulate_replay_attack()
                elif choice == '6':
                    self.simulate_mask_attack()
                elif choice == '7':
                    self.run_full_evaluation()
                elif choice == '8':
                    self.show_security_report()
                elif choice == '9':
                    self.export_report()
                elif choice == '0':
                    #print("\nCảm ơn đã sử dụng hệ thống!")
                    break
                else:
                    print("\n Lựa chọn không hợp lệ")
            except Exception as e:
                print(f"\nLỗi: {str(e)}")
                import traceback
                traceback.print_exc()


if __name__ == "__main__":
    try:
        system = FaceUnlockSecuritySystem()
        system.run()
    except KeyboardInterrupt:
        print("\n\nChương trình bị dừng bởi người dùng")
    except Exception as e:
        print(f"\n Lỗi nghiêm trọng: {str(e)}")
        import traceback
        traceback.print_exc()