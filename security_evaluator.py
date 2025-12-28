"""
SECURITY_EVALUATOR.PY - MODULE ĐÁNH GIÁ BẢO MẬT
Tính toán các chỉ số bảo mật và tạo báo cáo
"""

import numpy as np
import json
from datetime import datetime
from collections import defaultdict

class SecurityEvaluator:
    """Lớp đánh giá bảo mật hệ thống"""
    
    def __init__(self):
        """Khởi tạo security evaluator"""
        self.attack_results = defaultdict(list)
        print("Khởi tạo Security Evaluator")
    
    def record_attack_result(self, attack_type, results):
        """
        Ghi nhận kết quả tấn công
        
        Args:
            attack_type: Loại tấn công
            results: List kết quả
        """
        self.attack_results[attack_type].extend(results)
        print(f"Đã ghi nhận {len(results)} kết quả cho {attack_type}")
    
    def calculate_metrics(self, attack_type):
        """
        Tính toán các chỉ số bảo mật
        
        Args:
            attack_type: Loại tấn công
            
        Returns:
            Dictionary chứa các metrics
        """
        results = self.attack_results[attack_type]
        
        if len(results) == 0:
            return None
        
        # Tính toán các chỉ số
        total = len(results)
        accepted = sum(1 for r in results if r['accepted'])
        rejected = total - accepted
        
        # True/False Positive/Negative
        if attack_type == 'real_face':
            # Với khuôn mặt thật: accepted = TP, rejected = FN
            tp = accepted
            fn = rejected
            fp = 0
            tn = 0
            
            accuracy = tp / total if total > 0 else 0
            far = 0  # FAR không áp dụng cho genuine
            frr = fn / total if total > 0 else 0
            
        else:
            # Với tấn công: rejected = TN, accepted = FP
            fp = accepted  # False Positive (tấn công thành công)
            tn = rejected  # True Negative (chặn được)
            tp = 0
            fn = 0
            
            accuracy = tn / total if total > 0 else 0
            far = fp / total if total > 0 else 0  # False Acceptance Rate
            frr = 0  # FRR không áp dụng cho impostor
        
        # Thời gian xác thực
        auth_times = [r['auth_time_ms'] for r in results]
        avg_auth_time = np.mean(auth_times)
        std_auth_time = np.std(auth_times)
        
        # Liveness scores
        liveness_scores = [r['liveness_score'] for r in results]
        avg_liveness = np.mean(liveness_scores)
        
        # Confidence scores
        confidence_scores = [r['confidence'] for r in results if r['recognized']]
        avg_confidence = np.mean(confidence_scores) if confidence_scores else 0
        
        metrics = {
            'attack_type': attack_type,
            'total_tests': total,
            'accepted': accepted,
            'rejected': rejected,
            'accuracy': accuracy,
            'far': far,  # False Acceptance Rate
            'frr': frr,  # False Rejection Rate
            'avg_auth_time_ms': avg_auth_time,
            'std_auth_time_ms': std_auth_time,
            'avg_liveness_score': avg_liveness,
            'avg_confidence': avg_confidence,
            'true_positive': tp,
            'false_positive': fp,
            'true_negative': tn,
            'false_negative': fn
        }
        
        return metrics
    
    def calculate_overall_security_score(self):
        """
        Tính điểm bảo mật tổng thể (0-100)
        
        Returns:
            Điểm bảo mật
        """
        scores = []
        
        # 1. Điểm nhận dạng khuôn mặt thật
        real_metrics = self.calculate_metrics('real_face')
        if real_metrics:
            # Điểm cao nếu accuracy cao và FRR thấp
            real_score = real_metrics['accuracy'] * 100
            scores.append(('Recognition', real_score))
        
        # 2. Điểm chống Print Attack
        print_metrics = self.calculate_metrics('print_attack')
        if print_metrics:
            # Điểm cao nếu FAR thấp (ít tấn công thành công)
            print_score = (1 - print_metrics['far']) * 100
            scores.append(('Print Attack Defense', print_score))
        
        # 3. Điểm chống Replay Attack
        replay_metrics = self.calculate_metrics('replay_attack')
        if replay_metrics:
            replay_score = (1 - replay_metrics['far']) * 100
            scores.append(('Replay Attack Defense', replay_score))
        
        # 4. Điểm chống Mask Attack
        mask_metrics = self.calculate_metrics('mask_attack')
        if mask_metrics:
            mask_score = (1 - mask_metrics['far']) * 100
            scores.append(('Mask Attack Defense', mask_score))
        
        if not scores:
            return 0, []
        
        # Tính điểm trung bình có trọng số
        weights = {
            'Recognition': 0.3,
            'Print Attack Defense': 0.25,
            'Replay Attack Defense': 0.25,
            'Mask Attack Defense': 0.2
        }
        
        weighted_scores = []
        for name, score in scores:
            weighted_score = score * weights.get(name, 0.25)
            weighted_scores.append((name, score, weighted_score))
        
        overall_score = sum(ws for _, _, ws in weighted_scores)
        
        return overall_score, scores
    
    def print_report(self):
        """In báo cáo bảo mật chi tiết"""
        print("\n" + "=" * 80)
        print("BÁO CÁO ĐÁNH GIÁ BẢO MẬT HỆ THỐNG FACE UNLOCK")
        print("=" * 80)
        print(f"Thời gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)
        
        # 1. Tổng quan
        print("\n1. TỔNG QUAN HỆ THỐNG")
        print("-" * 80)
        
        total_tests = sum(len(results) for results in self.attack_results.values())
        print(f"Tổng số test: {total_tests}")
        
        for attack_type, results in self.attack_results.items():
            print(f"  - {attack_type}: {len(results)} tests")
        
        # 2. Điểm bảo mật tổng thể
        overall_score, component_scores = self.calculate_overall_security_score()
        
        print(f"\nĐIỂM BẢO MẬT TỔNG THỂ: {overall_score:.1f}/100")
        
        if overall_score >= 90:
            level = "XUẤT SẮC"
            color = "🟢"
        elif overall_score >= 75:
            level = "TỐT"
            color = "🟡"
        elif overall_score >= 60:
            level = "TRUNG BÌNH"
            color = "🟠"
        else:
            level = "YẾU"
            color = "🔴"
        
        print(f"Mức độ bảo mật: {color} {level}")
        
        # 3. Chi tiết từng loại test
        print("\n" + "=" * 80)
        print("2. CHI TIẾT CÁC CHỈ SỐ BẢO MẬT")
        print("=" * 80)
        
        for attack_type in ['real_face', 'print_attack', 'replay_attack', 'mask_attack']:
            metrics = self.calculate_metrics(attack_type)
            
            if metrics:
                print(f"\n{attack_type.upper().replace('_', ' ')}")
                print("-" * 80)
                print(f"  Tổng số test:           {metrics['total_tests']}")
                print(f"  Chấp nhận (Accepted):   {metrics['accepted']}")
                print(f"  Từ chối (Rejected):     {metrics['rejected']}")
                print(f"  Accuracy:               {metrics['accuracy']:.2%}")
                print(f"  FAR (False Accept):     {metrics['far']:.2%}")
                print(f"  FRR (False Reject):     {metrics['frr']:.2%}")
                print(f"  Thời gian xác thực:     {metrics['avg_auth_time_ms']:.1f} ± {metrics['std_auth_time_ms']:.1f} ms")
                print(f"  Liveness Score TB:      {metrics['avg_liveness_score']:.2f}")
                print(f"  Confidence TB:          {metrics['avg_confidence']:.2f}")
                
                # Confusion Matrix
                print(f"\n  Confusion Matrix:")
                if attack_type == 'real_face':
                    print(f"    True Positive:  {metrics['true_positive']:3d}  (Nhận dạng đúng)")
                    print(f"    False Negative: {metrics['false_negative']:3d}  (Từ chối nhầm)")
                else:
                    print(f"    True Negative:  {metrics['true_negative']:3d}  (Chặn được)")
                    print(f"    False Positive: {metrics['false_positive']:3d}  (Tấn công thành công)")
        
        # 4. So sánh các loại tấn công
        print("\n" + "=" * 80)
        print("3. SO SÁNH HIỆU QUẢ PHÒNG THỦ")
        print("=" * 80)
        
        attack_types = ['print_attack', 'replay_attack', 'mask_attack']
        attack_names = ['Print Attack', 'Replay Attack', 'Mask Attack']
        
        print(f"\n{'Loại tấn công':<20} {'Tỷ lệ chặn':<15} {'Tỷ lệ thành công':<20} {'Đánh giá'}")
        print("-" * 80)
        
        for att_type, att_name in zip(attack_types, attack_names):
            metrics = self.calculate_metrics(att_type)
            if metrics:
                block_rate = 1 - metrics['far']
                success_rate = metrics['far']
                
                if block_rate >= 0.95:
                    rating = "Rất tốt 🟢"
                elif block_rate >= 0.80:
                    rating = "Tốt 🟡"
                elif block_rate >= 0.60:
                    rating = "Trung bình 🟠"
                else:
                    rating = "Yếu 🔴"
                
                print(f"{att_name:<20} {block_rate:>6.1%}          {success_rate:>6.1%}               {rating}")
        
        # 5. Khuyến nghị
        print("\n" + "=" * 80)
        print("4. PHÂN TÍCH & KHUYẾN NGHỊ")
        print("=" * 80)
        
        recommendations = []
        
        # Phân tích từng loại
        for att_type in attack_types:
            metrics = self.calculate_metrics(att_type)
            if metrics and metrics['far'] > 0.2:  # FAR > 20%
                att_name = att_type.replace('_', ' ').title()
                recommendations.append(
                    f"{att_name}: Tỷ lệ tấn công thành công cao ({metrics['far']:.1%})"
                )
        
        # Kiểm tra FRR
        real_metrics = self.calculate_metrics('real_face')
        if real_metrics and real_metrics['frr'] > 0.1:  # FRR > 10%
            recommendations.append(
                f"False Rejection Rate cao ({real_metrics['frr']:.1%}) - Người dùng thật bị từ chối nhiều"
            )
        
        if recommendations:
            print("\nCÁC VẤN ĐỀ CẦN KHẮC PHỤC:")
            for rec in recommendations:
                print(f"  {rec}")
            
            print("\nKHUYẾN NGHỊ CẢI THIỆN:")
            print("  1. Tăng cường Liveness Detection")
            print("     - Thêm phát hiện nhiệt độ da")
            print("     - Cải thiện thuật toán phát hiện texture")
            print("     - Yêu cầu nhiều hành động (nháy mắt, quay đầu)")
            print("  2. Sử dụng model deep learning mạnh hơn (FaceNet, ArcFace)")
            print("  3. Kết hợp nhiều phương thức xác thực (Multi-factor)")
            print("  4. Thu thập thêm dữ liệu training đa dạng")
            print("  5. Triển khai depth sensing (camera 3D)")
        else:
            print("\nHệ thống hoạt động tốt, không có vấn đề nghiêm trọng")
        
        # 6. Kết luận
        print("\n" + "=" * 80)
        print("5. KẾT LUẬN")
        print("=" * 80)
        
        print(f"\nHệ thống Face Unlock đạt điểm bảo mật: {overall_score:.1f}/100 ({level})")
        
        if overall_score >= 75:
            print("\nHệ thống có độ bảo mật tốt, phù hợp để sử dụng trong các ứng dụng")
            print("  thông thường với mức độ rủi ro chấp nhận được.")
        else:
            print("\nHệ thống còn nhiều lỗ hổng bảo mật, CẦN CẢI THIỆN trước khi")
            print("  triển khai thực tế để tránh rủi ro bị tấn công giả mạo.")
        
        print("\n" + "=" * 80)
    
    def export_report(self, filename=None):
        """
        Xuất báo cáo ra file JSON
        
        Args:
            filename: Tên file (mặc định: report_YYYYMMDD_HHMMSS.json)
            
        Returns:
            Tên file đã xuất
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'security_report_{timestamp}.json'
        
        # Tính toán metrics
        report = {
            'timestamp': datetime.now().isoformat(),
            'overall_score': self.calculate_overall_security_score()[0],
            'metrics': {}
        }
        
        for attack_type in self.attack_results.keys():
            metrics = self.calculate_metrics(attack_type)
            if metrics:
                report['metrics'][attack_type] = metrics
        
        # Lưu raw results
        report['raw_results'] = {}
        for attack_type, results in self.attack_results.items():
            report['raw_results'][attack_type] = results
        
        # Ghi file
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        return filename
    
    def export_csv(self, filename=None):
        """Xuất kết quả ra file CSV"""
        import pandas as pd
        
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'security_results_{timestamp}.csv'
        
        # Tạo DataFrame từ tất cả results
        all_results = []
        for attack_type, results in self.attack_results.items():
            for result in results:
                result['attack_type'] = attack_type
                all_results.append(result)
        
        df = pd.DataFrame(all_results)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        
        print(f"Đã xuất {len(all_results)} kết quả ra {filename}")
        return filename