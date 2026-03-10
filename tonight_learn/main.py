#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
今天晚上学什么？ - 学习计划管理系统

主要功能：
0. 为学习方向制定学习大纲，永久保存，支持自定义修改
1. 从数个选项中随机抽取一项
2. 结合抽取选项在大纲中的进度，精确告诉今晚的学习内容、预计时间、检验方式
3. 询问学习进度，并保存
"""

import json
import random
import os
from datetime import datetime
from typing import Dict, List, Optional, Any

# 数据文件路径
DATA_FILE = "learning_data.json"


class LearningManager:
    def __init__(self, data_file: str = DATA_FILE):
        self.data_file = data_file
        self.data = self.load_data()
    
    def load_data(self) -> Dict[str, Any]:
        """加载学习数据"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "outlines": {},  # 学习方向 -> 大纲
            "progress": {},  # 学习方向 -> {主题 -> 当前进度}
            "history": []    # 学习历史记录
        }
    
    def save_data(self):
        """保存学习数据"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
        print("✓ 数据已保存")
    
    def create_outline(self, direction: str, outline: List[Dict[str, Any]]):
        """
        功能0: 创建或更新学习大纲
        
        Args:
            direction: 学习方向名称
            outline: 大纲列表，每个元素包含：
                - topic: 主题名称
                - subtopics: 子主题列表
                - estimated_time: 预计学习时间（分钟）
                - verification: 检验方式
        """
        self.data["outlines"][direction] = outline
        if direction not in self.data["progress"]:
            self.data["progress"][direction] = {}
            # 初始化所有主题的进度为0
            for item in outline:
                self.data["progress"][direction][item["topic"]] = 0
        self.save_data()
        print(f"✓ 已为 '{direction}' 创建/更新学习大纲，共 {len(outline)} 个主题")
    
    def view_outline(self, direction: str) -> Optional[List[Dict[str, Any]]]:
        """查看指定方向的大纲"""
        return self.data["outlines"].get(direction)
    
    def list_directions(self) -> List[str]:
        """列出所有学习方向"""
        return list(self.data["outlines"].keys())
    
    def random_select(self, direction: str) -> Optional[str]:
        """
        功能1: 从指定方向的选项中随机抽取一项
        
        Args:
            direction: 学习方向
            
        Returns:
            抽取的主题名称
        """
        if direction not in self.data["outlines"]:
            print(f"✗ 未找到学习方向: {direction}")
            return None
        
        outline = self.data["outlines"][direction]
        topics = [item["topic"] for item in outline]
        selected = random.choice(topics)
        print(f"🎲 随机抽取结果: {selected}")
        return selected
    
    def get_tonight_plan(self, direction: str, topic: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        功能2: 获取今晚的学习计划
        
        Args:
            direction: 学习方向
            topic: 指定主题（可选，不指定则随机抽取）
            
        Returns:
            学习计划详情
        """
        if direction not in self.data["outlines"]:
            print(f"✗ 未找到学习方向: {direction}")
            return None
        
        # 如果没有指定主题，则随机抽取
        if topic is None:
            topic = self.random_select(direction)
            if topic is None:
                return None
        
        # 查找主题详情
        outline = self.data["outlines"][direction]
        topic_info = None
        for item in outline:
            if item["topic"] == topic:
                topic_info = item
                break
        
        if topic_info is None:
            print(f"✗ 未找到主题: {topic}")
            return None
        
        # 获取当前进度
        current_progress = self.data["progress"].get(direction, {}).get(topic, 0)
        
        # 计算今晚的学习内容
        total_subtopics = len(topic_info.get("subtopics", []))
        completed_subtopics = int(total_subtopics * current_progress / 100)
        remaining_subtopics = topic_info.get("subtopics", [])[completed_subtopics:]
        
        # 如果该主题已完成，建议复习或进入下一主题
        if current_progress >= 100:
            study_content = f"【复习】{topic} - 建议复习全部内容或开始新主题"
            tonight_tasks = topic_info.get("subtopics", [])
        elif len(remaining_subtopics) == 0:
            study_content = f"【完成】{topic} - 标记为完成后请手动重置或开始新主题"
            tonight_tasks = []
        else:
            # 今晚学习1-2个子主题
            tasks_count = min(2, len(remaining_subtopics))
            tonight_tasks = remaining_subtopics[:tasks_count]
            study_content = f"【新学】{topic} - 进度 {current_progress}%"
        
        plan = {
            "direction": direction,
            "topic": topic,
            "study_content": study_content,
            "tonight_tasks": tonight_tasks,
            "estimated_time": topic_info.get("estimated_time", 60),
            "verification_method": topic_info.get("verification", "自我测试"),
            "current_progress": current_progress,
            "total_subtopics": total_subtopics,
            "completed_subtopics": completed_subtopics
        }
        
        return plan
    
    def display_plan(self, plan: Dict[str, Any]):
        """格式化显示学习计划"""
        print("\n" + "="*50)
        print("📚 今晚学习计划")
        print("="*50)
        print(f"学习方向: {plan['direction']}")
        print(f"选择主题: {plan['topic']}")
        print(f"学习内容: {plan['study_content']}")
        print(f"当前进度: {plan['current_progress']}% ({plan['completed_subtopics']}/{plan['total_subtopics']} 子主题)")
        print("\n📋 今晚任务:")
        if plan['tonight_tasks']:
            for i, task in enumerate(plan['tonight_tasks'], 1):
                print(f"  {i}. {task}")
        else:
            print("  无具体任务（主题已完成或需手动调整）")
        print(f"\n⏱️  预计时间: {plan['estimated_time']} 分钟")
        print(f"✅ 检验方式: {plan['verification_method']}")
        print("="*50 + "\n")
    
    def update_progress(self, direction: str, topic: str, new_progress: int):
        """
        功能3: 更新学习进度
        
        Args:
            direction: 学习方向
            topic: 主题名称
            new_progress: 新进度 (0-100)
        """
        if direction not in self.data["outlines"]:
            print(f"✗ 未找到学习方向: {direction}")
            return
        
        if topic not in self.data["progress"].get(direction, {}):
            print(f"✗ 未找到主题: {topic}")
            return
        
        if not 0 <= new_progress <= 100:
            print("✗ 进度必须在 0-100 之间")
            return
        
        old_progress = self.data["progress"][direction][topic]
        self.data["progress"][direction][topic] = new_progress
        
        # 记录历史
        self.data["history"].append({
            "timestamp": datetime.now().isoformat(),
            "direction": direction,
            "topic": topic,
            "old_progress": old_progress,
            "new_progress": new_progress
        })
        
        self.save_data()
        print(f"✓ 已更新 '{topic}' 的进度: {old_progress}% → {new_progress}%")
    
    def ask_progress(self, direction: str, topic: Optional[str] = None):
        """
        功能3: 询问并更新学习进度
        
        Args:
            direction: 学习方向
            topic: 主题名称（可选，不指定则使用当前进度最高的主题）
        """
        if direction not in self.data["outlines"]:
            print(f"✗ 未找到学习方向: {direction}")
            return
        
        # 如果没有指定主题，选择一个需要学习的主题
        if topic is None:
            progress_dict = self.data["progress"].get(direction, {})
            # 选择进度最低且未完成的主题
            incomplete_topics = [(t, p) for t, p in progress_dict.items() if p < 100]
            if not incomplete_topics:
                print("✓ 所有主题都已完成！")
                return
            # 按进度排序，选择进度最低的
            incomplete_topics.sort(key=lambda x: x[1])
            topic = incomplete_topics[0][0]
        
        current_progress = self.data["progress"].get(direction, {}).get(topic, 0)
        print(f"\n当前主题 '{topic}' 的进度: {current_progress}%")
        print("请输入新的进度 (0-100)，或直接回车跳过:")
        
        try:
            user_input = input("> ").strip()
            if user_input:
                new_progress = int(user_input)
                if 0 <= new_progress <= 100:
                    self.update_progress(direction, topic, new_progress)
                else:
                    print("✗ 进度必须在 0-100 之间")
            else:
                print("○ 跳过进度更新")
        except ValueError:
            print("✗ 请输入有效的数字")
        except EOFError:
            print("\n○ 输入结束，跳过进度更新")
    
    def show_history(self, limit: int = 10):
        """显示最近的学习历史"""
        history = self.data.get("history", [])[-limit:]
        if not history:
            print("暂无学习历史记录")
            return
        
        print("\n📜 最近学习历史:")
        print("-" * 50)
        for record in reversed(history):
            timestamp = record["timestamp"][:16].replace("T", " ")
            print(f"{timestamp} | {record['direction']} - {record['topic']}")
            print(f"              进度: {record['old_progress']}% → {record['new_progress']}%")
        print("-" * 50)


def main():
    """主程序入口"""
    manager = LearningManager()
    
    print("\n" + "="*50)
    print("🌙 今天晚上学什么？")
    print("="*50)
    
    while True:
        print("\n请选择操作:")
        print("1. 创建/修改学习大纲")
        print("2. 列出所有学习方向")
        print("3. 随机抽取学习主题")
        print("4. 获取今晚学习计划")
        print("5. 更新学习进度")
        print("6. 查看学习历史")
        print("7. 退出")
        
        try:
            choice = input("\n请输入选项 (1-7): ").strip()
        except EOFError:
            print("\n再见！")
            break
        
        if choice == "1":
            # 创建/修改学习大纲
            direction = input("请输入学习方向名称: ").strip()
            if not direction:
                print("✗ 学习方向不能为空")
                continue
            
            print(f"\n为 '{direction}' 添加主题 (输入 'done' 结束):")
            outline = []
            topic_num = 1
            
            while True:
                print(f"\n--- 主题 {topic_num} ---")
                topic_name = input("主题名称: ").strip()
                if topic_name.lower() == 'done':
                    break
                
                subtopics_str = input("子主题列表 (用逗号分隔): ").strip()
                subtopics = [s.strip() for s in subtopics_str.split(",") if s.strip()]
                
                try:
                    est_time = int(input("预计学习时间 (分钟): ").strip() or "60")
                except ValueError:
                    est_time = 60
                
                verification = input("检验方式: ").strip() or "自我测试"
                
                outline.append({
                    "topic": topic_name,
                    "subtopics": subtopics,
                    "estimated_time": est_time,
                    "verification": verification
                })
                topic_num += 1
            
            if outline:
                manager.create_outline(direction, outline)
            else:
                print("○ 未添加任何主题")
        
        elif choice == "2":
            # 列出所有学习方向
            directions = manager.list_directions()
            if directions:
                print("\n📚 学习方向列表:")
                for i, d in enumerate(directions, 1):
                    outline = manager.view_outline(d)
                    topic_count = len(outline) if outline else 0
                    print(f"  {i}. {d} ({topic_count} 个主题)")
            else:
                print("暂无学习方向，请先创建大纲")
        
        elif choice == "3":
            # 随机抽取
            directions = manager.list_directions()
            if not directions:
                print("暂无学习方向，请先创建大纲")
                continue
            
            if len(directions) == 1:
                direction = directions[0]
            else:
                print("\n选择学习方向:")
                for i, d in enumerate(directions, 1):
                    print(f"  {i}. {d}")
                try:
                    idx = int(input("请输入序号: ").strip()) - 1
                    if 0 <= idx < len(directions):
                        direction = directions[idx]
                    else:
                        print("✗ 无效的序号")
                        continue
                except ValueError:
                    print("✗ 请输入有效的数字")
                    continue
            
            manager.random_select(direction)
        
        elif choice == "4":
            # 获取今晚学习计划
            directions = manager.list_directions()
            if not directions:
                print("暂无学习方向，请先创建大纲")
                continue
            
            if len(directions) == 1:
                direction = directions[0]
            else:
                print("\n选择学习方向:")
                for i, d in enumerate(directions, 1):
                    print(f"  {i}. {d}")
                try:
                    idx = int(input("请输入序号: ").strip()) - 1
                    if 0 <= idx < len(directions):
                        direction = directions[idx]
                    else:
                        print("✗ 无效的序号")
                        continue
                except ValueError:
                    print("✗ 请输入有效的数字")
                    continue
            
            # 询问是否指定主题
            specify = input("是否指定主题？(y/n): ").strip().lower()
            topic = None
            if specify == 'y':
                outline = manager.view_outline(direction)
                if outline:
                    print("\n可用主题:")
                    for i, item in enumerate(outline, 1):
                        progress = manager.data["progress"].get(direction, {}).get(item["topic"], 0)
                        print(f"  {i}. {item['topic']} (进度: {progress}%)")
                    try:
                        idx = int(input("请输入主题序号: ").strip()) - 1
                        if 0 <= idx < len(outline):
                            topic = outline[idx]["topic"]
                        else:
                            print("✗ 无效的序号，将随机抽取")
                    except ValueError:
                        print("✗ 无效的输入，将随机抽取")
            
            plan = manager.get_tonight_plan(direction, topic)
            if plan:
                manager.display_plan(plan)
        
        elif choice == "5":
            # 更新学习进度
            directions = manager.list_directions()
            if not directions:
                print("暂无学习方向，请先创建大纲")
                continue
            
            if len(directions) == 1:
                direction = directions[0]
            else:
                print("\n选择学习方向:")
                for i, d in enumerate(directions, 1):
                    print(f"  {i}. {d}")
                try:
                    idx = int(input("请输入序号: ").strip()) - 1
                    if 0 <= idx < len(directions):
                        direction = directions[idx]
                    else:
                        print("✗ 无效的序号")
                        continue
                except ValueError:
                    print("✗ 请输入有效的数字")
                    continue
            
            manager.ask_progress(direction)
        
        elif choice == "6":
            # 查看学习历史
            manager.show_history()
        
        elif choice == "7":
            print("\n再见！祝你学习愉快！📚✨")
            break
        
        else:
            print("✗ 无效的选项，请输入 1-7")


if __name__ == "__main__":
    main()
