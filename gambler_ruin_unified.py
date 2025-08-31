#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
赌徒破产理论统一计算器
支持三种计算方式：理论计算、蒙特卡洛模拟、马尔可夫链分析
"""

import random
import numpy as np
import matplotlib.pyplot as plt
import time
from typing import Tuple, List, Dict

# 配置中文字体显示
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

class GamblerRuinCalculator:
    def __init__(self, initial_capital=10000, odds_ratio=2.0, bet_amount=1, num_rounds=100, max_rounds_per_game=1000):
        """
        初始化参数
        :param initial_capital: 初始资金
        :param odds_ratio: 赔率（赢时获得的倍数）
        :param bet_amount: 每次投注金额
        :param num_rounds: 模拟轮次
        :param max_rounds_per_game: 单次游戏最大轮数限制
        """
        self.initial_capital = initial_capital
        self.odds_ratio = odds_ratio
        self.bet_amount = bet_amount
        self.num_rounds = num_rounds
        self.max_rounds_per_game = max_rounds_per_game
        
    def theoretical_calculation(self, win_prob: float) -> Dict:
        """
        理论计算破产概率
        基于赌徒破产理论公式
        """
        print(f"=== 理论计算 ===")
        print(f"参数: 初始资金={self.initial_capital}, 赔率=1:{self.odds_ratio}, 投注={self.bet_amount}, 赢率={win_prob:.3f}")
        
        # 特殊情况：一次性决定成败（投注金额≥初始资金）
        if self.bet_amount >= self.initial_capital:
            print("检测到一次性决定场景：投注金额≥初始资金")
            print("破产概率 = 输的概率 = 1 - 赢率")
            ruin_prob = 1.0 - win_prob
            expected_value = win_prob * (self.odds_ratio - 1) * self.bet_amount - (1 - win_prob) * self.bet_amount
            
            result = {
                'method': '理论计算',
                'ruin_probability': ruin_prob,
                'expected_value': expected_value,
                'win_probability': win_prob,
                'is_single_bet': True
            }
            print(f"理论破产概率: {ruin_prob:.6f} (一次性决定)")
            print(f"期望值: {expected_value:.6f}")
            return result
        
        # 期望值计算
        # 赢：获得 (赔率 - 1) * 投注金额，输：失去投注金额
        expected_value = win_prob * (self.odds_ratio - 1) * self.bet_amount - (1 - win_prob) * self.bet_amount
        expected_value = self.bet_amount * (win_prob * (self.odds_ratio - 1) - (1 - win_prob))
        expected_value = self.bet_amount * (win_prob * self.odds_ratio - 1)
        
        # 正确的理论破产概率计算
        # 赌徒破产问题：赢时净收益 a，输时净损失 b
        p = win_prob  # 赢的概率
        q = 1 - win_prob  # 输的概率
        a = (self.odds_ratio - 1) * self.bet_amount  # 赢时净收益
        b = self.bet_amount  # 输时净损失
        N = self.initial_capital  # 初始资金
        
        print(f"详细参数: 赢时净收益={a}, 输时净损失={b}, 赢概率={p:.3f}, 输概率={q:.3f}")
        
        # 检查游戏公平性：pa vs qb
        left_side = p * a
        right_side = q * b
        fairness_diff = abs(left_side - right_side)
        
        print(f"公平性检查: pa={left_side:.6f}, qb={right_side:.6f}, 差值={fairness_diff:.6f}")
        
        if fairness_diff < 1e-10:  # 公平游戏（pa = qb）
            print("检测到公平游戏，必然破产")
            ruin_prob = 1.0
        else:
            # 非公平游戏的破产概率计算
            # 使用正确的赌徒破产公式
            
            if left_side < right_side:  # pa < qb，负期望值游戏
                print("负期望值游戏")
                # 对于目标资金为无穷大的情况
                # P(破产) = (q*b / p*a)^(N/b)
                ratio_base = (q * b) / (p * a)
                power = N / b
                ruin_prob = ratio_base ** power
                
                # 确保概率在[0,1]范围内
                ruin_prob = min(1.0, ruin_prob)
                
            else:  # pa > qb，正期望值游戏
                print("正期望值游戏")
                # 对于目标资金为无穷大的情况
                # P(破产) = (q*b / p*a)^(N/b)
                ratio_base = (q * b) / (p * a)
                power = N / b
                ruin_prob = ratio_base ** power
                
                print(f"计算详情: 比值基数={ratio_base:.6f}, 指数={power:.1f}")
        
        # 验证计算合理性
        if not (0 <= ruin_prob <= 1):
            print(f"警告: 计算结果超出概率范围 [0,1]: {ruin_prob}")
            ruin_prob = max(0, min(1, ruin_prob))
        
        result = {
            'method': '理论计算',
            'ruin_probability': ruin_prob,
            'expected_value': expected_value,
            'win_probability': win_prob
        }
        
        print(f"理论破产概率: {ruin_prob:.6f}")
        print(f"期望值: {expected_value:.6f}")
        return result
    
    def monte_carlo_simulation(self, win_prob: float, target_precision: float = 0.01, 
                             min_simulations: int = 1000, max_simulations: int = 100000) -> Dict:
        """
        改进的蒙特卡洛模拟
        支持自适应样本大小、置信区间计算和性能优化
        """
        print(f"\n=== 蒙特卡洛模拟 (改进版) ===\n")
        print(f"参数: 初始资金={self.initial_capital}, 赔率=1:{self.odds_ratio}, 投注={self.bet_amount}, 赢率={win_prob:.3f}")
        
        # 特殊情况：一次性决定成败（投注金额≥初始资金）
        if self.bet_amount >= self.initial_capital:
            print("检测到一次性决定场景：投注金额≥初始资金")
            print("破产概率 = 输的概率 = 1 - 赢率")
            ruin_prob = 1.0 - win_prob
            
            # 模拟验证
            simulations = min_simulations
            rng = np.random.default_rng(seed=None)
            wins = rng.random(simulations) < win_prob
            ruin_count = np.sum(~wins)  # 输即破产
            simulated_ruin_prob = ruin_count / simulations
            
            result = {
                'method': '蒙特卡洛模拟',
                'ruin_probability': ruin_prob,  # 返回理论值
                'simulated_ruin_probability': simulated_ruin_prob,
                'win_probability': win_prob,
                'total_simulations': simulations,
                'is_single_bet': True,
                'confidence_interval': (ruin_prob, ruin_prob),  # 确定结果
                'computation_time': 0.001
            }
            print(f"理论破产概率: {ruin_prob:.6f} (一次性决定)")
            print(f"模拟破产概率: {simulated_ruin_prob:.6f} (验证用)")
            return result
        
        print(f"目标精度: {target_precision:.1%}")
        print(f"样本范围: {min_simulations}-{max_simulations}")
        
        start_time = time.time()
        
        # 使用numpy的高质量随机数生成器
        rng = np.random.default_rng(seed=None)  # 可以设置固定种子以便复现
        
        # 动态调整最大轮数（性能优化）
        adaptive_max_rounds = self.max_rounds_per_game
        
        print(f"自适应最大轮数: {adaptive_max_rounds}")
        
        # 自适应采样
        ruin_results = []  # 存储破产结果（0或1）
        rounds_to_ruin = []
        final_capitals = []
        batch_size = min(1000, min_simulations // 4)  # 批处理大小
        
        total_simulations = 0
        confidence_interval_width = float('inf')
        
        while total_simulations < max_simulations:
            # 批量模拟
            batch_ruins = []
            batch_rounds = []
            batch_capitals = []
            
            for _ in range(batch_size):
                capital = self.initial_capital
                rounds = 0
                
                # 预生成随机数提高性能（大幅减少轮数）
                max_possible_rounds = adaptive_max_rounds
                random_outcomes = rng.random(max_possible_rounds) < win_prob
                
                # 模拟单次游戏
                for outcome in random_outcomes:
                    if capital < self.bet_amount:
                        break
                    
                    if outcome:  # 赢
                        capital += self.bet_amount * (self.odds_ratio - 1)
                    else:  # 输
                        capital -= self.bet_amount
                    
                    rounds += 1
                    
                    # 早期破产检测
                    if capital < self.bet_amount:
                        break
                
                # 记录结果
                is_ruined = 1 if capital < self.bet_amount else 0
                batch_ruins.append(is_ruined)
                batch_capitals.append(capital)
                
                if is_ruined:
                    batch_rounds.append(rounds)
            
            # 更新总体统计
            ruin_results.extend(batch_ruins)
            final_capitals.extend(batch_capitals)
            rounds_to_ruin.extend(batch_rounds)
            total_simulations += batch_size
            
            # 计算当前统计量
            if total_simulations >= min_simulations:
                current_ruin_prob = np.mean(ruin_results)
                n = len(ruin_results)
                
                # 计算95%置信区间
                if current_ruin_prob > 0 and current_ruin_prob < 1:
                    # 使用正态近似计算置信区间
                    std_error = np.sqrt(current_ruin_prob * (1 - current_ruin_prob) / n)
                    margin_error = 1.96 * std_error  # 95%置信水平
                    confidence_interval_width = 2 * margin_error
                    
                    # 检查是否达到目标精度
                    if confidence_interval_width <= target_precision:
                        print(f"达到目标精度！样本数: {total_simulations}")
                        break
                else:
                    # 极端情况（破产概率接近0或1）
                    if total_simulations >= min_simulations * 2:
                        print(f"极端概率情况，提前终止模拟。样本数: {total_simulations}")
                        break
            
            # 进度显示和强制退出检查
            if total_simulations % 1000 == 0:  # 更频繁的进度检查
                current_prob = np.mean(ruin_results) if ruin_results else 0
                print(f"进度: {total_simulations}/{max_simulations}, 当前破产概率: {current_prob:.4f}")
            
            # 强制退出条件：避免无限循环
            if total_simulations >= max_simulations:
                print(f"达到最大模拟次数限制: {total_simulations}")
                break
        
        end_time = time.time()
        
        # 最终统计计算
        ruin_probability = np.mean(ruin_results)
        ruin_count = sum(ruin_results)
        
        # 置信区间计算
        n = len(ruin_results)
        if ruin_probability > 0 and ruin_probability < 1:
            std_error = np.sqrt(ruin_probability * (1 - ruin_probability) / n)
            margin_error = 1.96 * std_error
            ci_lower = max(0, ruin_probability - margin_error)
            ci_upper = min(1, ruin_probability + margin_error)
        else:
            ci_lower = ci_upper = ruin_probability
            std_error = 0
            margin_error = 0  # 修复：极端情况下margin_error未定义的问题
        
        # 其他统计量
        avg_final_capital = np.mean(final_capitals)
        median_final_capital = np.median(final_capitals)
        std_final_capital = np.std(final_capitals)
        avg_rounds_to_ruin = np.mean(rounds_to_ruin) if rounds_to_ruin else 0
        
        # 跳过理论值比较以避免递归调用
        theoretical_prob = None
        bias = None
        relative_error = None
        
        result = {
            'method': '蒙特卡洛模拟(改进)',
            'ruin_probability': ruin_probability,
            'confidence_interval': (ci_lower, ci_upper),
            'standard_error': std_error,
            'ruin_count': ruin_count,
            'total_simulations': total_simulations,
            'avg_final_capital': avg_final_capital,
            'median_final_capital': median_final_capital,
            'std_final_capital': std_final_capital,
            'avg_rounds_to_ruin': avg_rounds_to_ruin,
            'computation_time': end_time - start_time,
            'win_probability': win_prob,
            'theoretical_comparison': {
                'theoretical_prob': theoretical_prob,
                'bias': bias,
                'relative_error_percent': relative_error
            },
            'convergence_info': {
                'target_precision': target_precision,
                'achieved_precision': confidence_interval_width,
                'converged': confidence_interval_width <= target_precision if confidence_interval_width != float('inf') else False
            }
        }
        
        # 详细输出
        print(f"破产次数: {ruin_count}/{total_simulations}")
        print(f"破产概率: {ruin_probability:.6f}")
        print(f"95%置信区间: [{ci_lower:.6f}, {ci_upper:.6f}] (±{margin_error:.6f})")
        print(f"标准误差: {std_error:.6f}")
        
        if theoretical_prob is not None:
            print(f"与理论值比较:")
            print(f"  理论值: {theoretical_prob:.6f}")
            print(f"  偏差: {bias:+.6f}")
            print(f"  相对误差: {relative_error:.2f}%")
        
        print(f"平均最终资金: {avg_final_capital:.2f} (±{std_final_capital:.2f})")
        print(f"平均破产轮数: {avg_rounds_to_ruin:.1f}")
        print(f"计算耗时: {end_time - start_time:.3f}秒")
        print(f"模拟效率: {total_simulations/(end_time - start_time):.0f} 次/秒")
        
        return result
    
    def markov_chain_analysis(self, win_prob: float, max_states: int = None) -> Dict:
        """
        改进的马尔可夫链分析
        包含公平游戏特殊处理和单次决定场景
        """
        print(f"\n=== 马尔可夫链分析 (改进版) ===\n")
        
        # 特殊情况：一次性决定成败（投注金额≥初始资金）
        if self.bet_amount >= self.initial_capital:
            print("检测到一次性决定场景：投注金额≥初始资金")
            print("破产概率 = 输的概率 = 1 - 赢率")
            ruin_prob = 1.0 - win_prob
            
            result = {
                'method': '马尔可夫链分析',
                'ruin_probability': ruin_prob,
                'win_probability': win_prob,
                'is_single_bet': True,
                'expected_ruin_time': 1.0,  # 一次决定
                'max_states': 2,  # 只有胜负两种状态
                'computation_time': 0.001
            }
            print(f"马尔可夫链破产概率: {ruin_prob:.6f} (一次性决定)")
            return result
        
        start_time = time.time()
        
        # 检查公平游戏条件
        p = win_prob
        q = 1 - win_prob
        a = (self.odds_ratio - 1) * self.bet_amount  # 赢时净收益
        b = self.bet_amount  # 输时净损失
        
        # 公平性检查
        fairness_diff = abs(p * a - q * b)
        is_fair_game = fairness_diff < 1e-10
        
        print(f"参数: 初始资金={self.initial_capital}, 赔率=1:{self.odds_ratio}, 投注={self.bet_amount}, 赢率={win_prob:.3f}")
        print(f"公平性检查: pa={p*a:.6f}, qb={q*b:.6f}, 差值={fairness_diff:.6f}")
        
        if is_fair_game:
            print("检测到公平游戏，直接返回理论结果")
            result = {
                'method': '马尔可夫链分析(改进)',
                'ruin_probability': 1.0,
                'expected_ruin_time': float('inf'),
                'max_states': 0,
                'initial_state': self.initial_capital // self.bet_amount,
                'computation_time': time.time() - start_time,
                'win_probability': win_prob,
                'matrix_condition_number': None,
                'is_fair_game': True
            }
            print(f"破产概率: 1.000000 (公平游戏必然破产)")
            print(f"期望破产时间: ∞轮 (公平游戏)")
            print(f"计算耗时: {result['computation_time']:.3f}秒")
            return result
        
        # 非公平游戏的马尔可夫链分析
        # 动态计算合适的状态空间大小（优化性能）
        if max_states is None:
            capital_units = self.initial_capital // self.bet_amount
            # 对于接近公平的游戏，限制状态空间大小以提升性能
            if fairness_diff < 10:  # 接近公平
                max_states = max(min(capital_units * 2, 1000), 200)
            else:
                max_states = max(min(capital_units * 2, 500), 100)
        
        print(f"动态状态空间大小: {max_states}")
        
        # 改进的状态定义：确保整数转移
        # 计算最小货币单位以支持非整数赔率
        from fractions import Fraction
        
        # 将赔率转换为分数以找到最小单位
        odds_fraction = Fraction(self.odds_ratio).limit_denominator(1000)
        win_ratio = odds_fraction - 1  # 净赢率
        
        # 找到能使转移为整数的最小单位
        # 状态单位 = 投注金额 / 分母
        state_unit = self.bet_amount / win_ratio.denominator
        
        print(f"赔率分数化: {self.odds_ratio} = {odds_fraction} = {win_ratio.numerator}/{win_ratio.denominator}")
        print(f"状态单位: {state_unit}元")
        
        # 重新计算状态
        initial_state = int(self.initial_capital // state_unit)
        if initial_state >= max_states - 1:
            initial_state = max_states - 2  # 保留边界状态
            print(f"警告: 初始状态超出范围，调整为 {initial_state}")
        
        # 精确计算状态转移（现在保证是整数）
        win_gain = int(win_ratio.numerator)  # 赢时净增加的单位
        lose_loss = int(win_ratio.denominator)  # 输时减少的单位
        
        print(f"详细计算: 赢时净收益={(self.odds_ratio - 1) * self.bet_amount}元 = {win_gain}单位")
        print(f"输时净损失={self.bet_amount}元 = {lose_loss}单位")
        
        print(f"状态转移: 赢时+{win_gain}单位, 输时-{lose_loss}单位")
        print(f"初始状态: {initial_state}单位")
        
        # 构建状态转移概率矩阵
        P = np.zeros((max_states, max_states))
        
        # 验证转移矩阵的有效性
        transition_count = 0
        
        # 改进的状态转移构建
        for i in range(1, max_states - 1):  # 排除吸收状态0和边界状态max_states-1
            # 赢的情况：增加win_gain个单位
            next_win_state = min(i + win_gain, max_states - 1)
            # 输的情况：减少lose_loss个单位
            next_lose_state = max(i - lose_loss, 0)
            
            P[i][next_win_state] = win_prob
            P[i][next_lose_state] = 1 - win_prob
            transition_count += 1
        
        # 吸收状态设置
        P[0][0] = 1.0  # 破产状态保持破产
        
        # 改进边界状态处理 - 对于接近公平的游戏
        if fairness_diff < 10:  # 接近公平的游戏
            # 上边界状态不设为吸收态，而是允许继续转移
            # 这样可以更好地模拟无限游戏的性质
            i = max_states - 1
            # 即使在边界，仍然可能输钱回到较低状态
            next_lose_state = max(i - lose_loss, 0)
            P[i][i] = win_prob  # 赢时保持在边界（近似处理）
            P[i][next_lose_state] = 1 - win_prob  # 输时回到较低状态
        else:
            # 非公平游戏，上限状态设为吸收态（成功终止）
            P[max_states - 1][max_states - 1] = 1.0
        
        # 验证转移矩阵：每行概率和应为1
        row_sums = np.sum(P, axis=1)
        if not np.allclose(row_sums, 1.0, atol=1e-10):
            print(f"警告: 转移矩阵行和不为1，最大偏差: {np.max(np.abs(row_sums - 1.0))}")
        
        # 计算破产概率
        n_transient = max_states - 2  # 瞬时状态数量
        
        if n_transient <= 0 or initial_state <= 0:
            ruin_prob = 1.0 if initial_state <= 0 else 0.0
            expected_ruin_time = 0
        else:
            # 提取子矩阵
            Q = P[1:max_states-1, 1:max_states-1]  # 瞬时状态间转移
            R = P[1:max_states-1, 0:1]  # 从瞬时状态到破产状态的转移
            
            try:
                # 使用更稳定的数值方法
                I_minus_Q = np.eye(n_transient) - Q
                
                # 检查矩阵条件数
                cond_num = np.linalg.cond(I_minus_Q)
                print(f"矩阵条件数: {cond_num:.2e}")
                
                if cond_num > 1e12:
                    print("警告: 矩阵条件数过大，可能存在数值不稳定")
                
                # 使用LU分解求解线性方程组而非直接求逆
                absorption_prob = np.linalg.solve(I_minus_Q, R.flatten())
                
                # 计算基础矩阵 N = (I - Q)^(-1)
                fundamental_matrix = np.linalg.solve(I_minus_Q, np.eye(n_transient))
                
                # 获取初始状态的破产概率
                if initial_state >= max_states - 1:
                    ruin_prob = 0.0
                    expected_ruin_time = 0
                else:
                    ruin_prob = absorption_prob[initial_state - 1]
                    # 期望破产时间 = 基础矩阵行和
                    expected_steps = np.sum(fundamental_matrix[initial_state - 1])
                    expected_ruin_time = expected_steps
                    
            except (np.linalg.LinAlgError, np.linalg.LinAlgWarning) as e:
                print(f"数值计算异常: {e}")
                print("使用改进的迭代方法")
                
                # 改进的迭代算法
                f = np.zeros(max_states)
                f[0] = 1.0  # 破产状态概率为1
                
                tolerance = 1e-10
                max_iterations = 10000
                
                for iteration in range(max_iterations):
                    f_new = f.copy()
                    max_change = 0
                    
                    for i in range(1, max_states - 1):
                        old_value = f_new[i]
                        f_new[i] = np.dot(P[i], f)
                        max_change = max(max_change, abs(f_new[i] - old_value))
                    
                    if max_change < tolerance:
                        print(f"迭代收敛，耗时 {iteration + 1} 轮，最大变化: {max_change:.2e}")
                        break
                    
                    f = f_new
                
                if iteration == max_iterations - 1:
                    print(f"警告: 迭代未完全收敛，最大变化: {max_change:.2e}")
                
                ruin_prob = f[initial_state] if initial_state < max_states else 0.0
                expected_ruin_time = 0  # 迭代方法无法直接计算期望时间
        
        end_time = time.time()
        
        # 结果验证
        if not (0 <= ruin_prob <= 1):
            print(f"警告: 破产概率超出有效范围 [0,1]: {ruin_prob}")
            ruin_prob = max(0, min(1, ruin_prob))
        
        result = {
            'method': '马尔可夫链分析(改进)',
            'ruin_probability': ruin_prob,
            'expected_ruin_time': expected_ruin_time,
            'max_states': max_states,
            'initial_state': initial_state,
            'computation_time': end_time - start_time,
            'win_probability': win_prob,
            'matrix_condition_number': cond_num if 'cond_num' in locals() else None,
            'is_fair_game': False,
            'fairness_diff': fairness_diff
        }
        
        print(f"破产概率: {ruin_prob:.6f}")
        print(f"期望破产时间: {expected_ruin_time:.1f}轮")
        print(f"计算耗时: {end_time - start_time:.3f}秒")
        
        return result
    
    def compare_methods(self, win_prob: float = 0.49) -> None:
        """
        比较三种方法的结果
        """
        print("\n" + "="*80)
        print("赌徒破产概率计算 - 三种方法比较")
        print("="*80)
        
        # 执行三种方法
        theoretical_result = self.theoretical_calculation(win_prob)
        
        # 使用配置的NUM_ROUNDS参数控制蒙特卡洛模拟次数
        monte_carlo_result = self.monte_carlo_simulation(
            win_prob, 
            min_simulations=self.num_rounds,    # = 100 (最小模拟次数)
            max_simulations=self.num_rounds*10   # = 1000 (最大模拟次数)
        )
        
        markov_result = self.markov_chain_analysis(win_prob, max_states=100)
        
        # 结果汇总
        print(f"\n{'='*80}")
        print("结果汇总:")
        print(f"{'='*80}")
        print(f"{'方法':<15} {'破产概率':<15} {'计算时间(秒)':<15}")
        print(f"{'-'*45}")
        print(f"{'理论计算':<15} {theoretical_result['ruin_probability']:<15.6f} {'N/A':<15}")
        print(f"{'蒙特卡洛':<15} {monte_carlo_result['ruin_probability']:<15.6f} {monte_carlo_result['computation_time']:<15.3f}")
        print(f"{'马尔可夫链':<15} {markov_result['ruin_probability']:<15.6f} {markov_result['computation_time']:<15.3f}")
        
        # 可视化比较
        methods = ['理论计算', '蒙特卡洛(改进)', '马尔可夫链(改进)']
        probabilities = [
            theoretical_result['ruin_probability'],
            monte_carlo_result['ruin_probability'], 
            markov_result['ruin_probability']
        ]
        
        plt.figure(figsize=(10, 6))
        bars = plt.bar(methods, probabilities, color=['skyblue', 'lightgreen', 'salmon'])
        plt.title(f'破产概率比较 (赢率={win_prob:.3f})')
        plt.ylabel('破产概率')
        plt.ylim(0, 1)
        
        # 在柱状图上显示数值
        for bar, prob in zip(bars, probabilities):
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{prob:.6f}', ha='center', va='bottom')
        
        plt.tight_layout()
        # plt.show()  # 临时禁用显示以避免阻塞

def main():
    """主函数 - 可配置参数"""
    # 可配置参数
    INITIAL_CAPITAL = 10000  # 初始资金
    ODDS_RATIO = 2.5       # 赔率 1:3， 赢了：获得投注 × 3.0 → 净收益 = 投注 × 2.0， 输了：失去投注金额
    BET_AMOUNT = 1000         # 每次投注金额
    NUM_ROUNDS = 100       # 模拟轮次（蒙特卡洛模拟次数）， 至少进行100次模拟，如果100次就达到目标精度，可以提前停止，上限保护：最多不超过1000次，避免无限计算
    MAX_ROUNDS_PER_GAME = 100000  # 单次游戏最大轮数限制（防止无限循环）
    WIN_PROBABILITY = 0.45    # 赢率
    
    print("赌徒破产理论计算器")
    print("="*50)
    print(f"配置参数:")
    print(f"  初始资金: {INITIAL_CAPITAL}")
    print(f"  赔率: 1:{ODDS_RATIO}")
    print(f"  每轮投注: {BET_AMOUNT}")
    print(f"  模拟轮次: {NUM_ROUNDS}")
    print(f"  单次游戏最大轮数: {MAX_ROUNDS_PER_GAME}")
    print(f"  赢率: {WIN_PROBABILITY}")
    print("="*50)
    
    # 创建计算器
    calculator = GamblerRuinCalculator(
        initial_capital=INITIAL_CAPITAL,
        odds_ratio=ODDS_RATIO,
        bet_amount=BET_AMOUNT,
        num_rounds=NUM_ROUNDS,
        max_rounds_per_game=MAX_ROUNDS_PER_GAME
    )
    
    # 运行比较
    calculator.compare_methods(WIN_PROBABILITY)

if __name__ == "__main__":
    main()