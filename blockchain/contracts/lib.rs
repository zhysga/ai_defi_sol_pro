"""
AI DeFi Solana智能合约
基于Python数据结构与语法习惯设计的Rust智能合约
"""

use anchor_lang::prelude::*;
use anchor_lang::solana_program::system_program;
use std::str::FromStr;

// 定义程序ID
declare_id!("AIDeFiSol1234567890abcdefghijklmnopqrstuvwxyzABCDE");

#[program]
pub mod ai_defi_sol {
    use super::*;
    
    /// 初始化AI DeFi程序
    pub fn initialize_program(
        ctx: Context<InitializeProgram>,
        name: String,
        description: String,
        admin: Pubkey
    ) -> Result<()> {
        let program_state = &mut ctx.accounts.program_state;
        program_state.name = name;
        program_state.description = description;
        program_state.admin = admin;
        program_state.created_at = Clock::get()?.unix_timestamp;
        program_state.updated_at = Clock::get()?.unix_timestamp;
        
        msg!("✅ AI DeFi程序初始化成功");
        msg!("📝 名称: {}", program_state.name);
        msg!("👤 管理员: {}", program_state.admin);
        
        Ok(())
    }
    
    /// 创建AI策略
    pub fn create_ai_strategy(
        ctx: Context<CreateAIStrategy>,
        strategy_id: String,
        strategy_type: String,
        parameters: Vec<StrategyParameter>,
        risk_level: u8
    ) -> Result<()> {
        let ai_strategy = &mut ctx.accounts.ai_strategy;
        ai_strategy.strategy_id = strategy_id;
        ai_strategy.strategy_type = strategy_type;
        ai_strategy.parameters = parameters;
        ai_strategy.risk_level = risk_level;
        ai_strategy.creator = ctx.accounts.signer.key();
        ai_strategy.created_at = Clock::get()?.unix_timestamp;
        ai_strategy.updated_at = Clock::get()?.unix_timestamp;
        ai_strategy.status = "active".to_string();
        
        msg!("✅ AI策略创建成功");
        msg!("📝 策略ID: {}", ai_strategy.strategy_id);
        msg!("👤 创建者: {}", ai_strategy.creator);
        
        Ok(())
    }
    
    /// 创建预测市场
    pub fn create_prediction_market(
        ctx: Context<CreatePredictionMarket>,
        market_id: String,
        title: String,
        description: String,
        outcomes: Vec<String>,
        end_time: i64
    ) -> Result<()> {
        let prediction_market = &mut ctx.accounts.prediction_market;
        prediction_market.market_id = market_id;
        prediction_market.title = title;
        prediction_market.description = description;
        prediction_market.outcomes = outcomes;
        prediction_market.end_time = end_time;
        prediction_market.creator = ctx.accounts.signer.key();
        prediction_market.created_at = Clock::get()?.unix_timestamp;
        prediction_market.status = "open".to_string();
        prediction_market.liquidity = 0;
        prediction_market.trading_volume = 0;
        
        msg!("✅ 预测市场创建成功");
        msg!("📝 市场ID: {}", prediction_market.market_id);
        msg!("📝 标题: {}", prediction_market.title);
        msg!("👤 创建者: {}", prediction_market.creator);
        
        Ok(())
    }
    
    /// 执行预测市场交易
    pub fn execute_prediction_trade(
        ctx: Context<ExecutePredictionTrade>,
        market_id: String,
        outcome_index: u8,
        amount: u64,
        trade_type: String
    ) -> Result<()> {
        let prediction_market = &mut ctx.accounts.prediction_market;
        let trader = &mut ctx.accounts.trader;
        
        // 检查市场状态
        if prediction_market.status != "open" {
            return err!(ErrorCode::MarketNotOpen);
        }
        
        // 检查交易时间
        if Clock::get()?.unix_timestamp > prediction_market.end_time {
            return err!(ErrorCode::MarketClosed);
        }
        
        // 检查结果索引
        if outcome_index as usize >= prediction_market.outcomes.len() {
            return err!(ErrorCode::InvalidOutcome);
        }
        
        // 执行交易逻辑
        prediction_market.trading_volume += amount;
        
        // 更新交易者持仓
        trader.total_trades += 1;
        trader.updated_at = Clock::get()?.unix_timestamp;
        
        msg!("✅ 预测市场交易成功");
        msg!("📝 市场ID: {}", market_id);
        msg!("🎯 结果索引: {}", outcome_index);
        msg!("💵 金额: {}", amount);
        msg!("📊 交易类型: {}", trade_type);
        
        Ok(())
    }
    
    /// 结算预测市场
    pub fn settle_prediction_market(
        ctx: Context<SettlePredictionMarket>,
        market_id: String,
        final_outcome_index: u8
    ) -> Result<()> {
        let prediction_market = &mut ctx.accounts.prediction_market;
        
        // 检查市场状态
        if prediction_market.status != "open" {
            return err!(ErrorCode::MarketNotOpen);
        }
        
        // 检查交易时间
        if Clock::get()?.unix_timestamp <= prediction_market.end_time {
            return err!(ErrorCode::MarketStillOpen);
        }
        
        // 检查结果索引
        if final_outcome_index as usize >= prediction_market.outcomes.len() {
            return err!(ErrorCode::InvalidOutcome);
        }
        
        // 结算市场
        prediction_market.status = "settled".to_string();
        prediction_market.final_outcome_index = Some(final_outcome_index);
        prediction_market.settlement_time = Some(Clock::get()?.unix_timestamp);
        
        msg!("✅ 预测市场结算成功");
        msg!("📝 市场ID: {}", market_id);
        msg!("🎯 最终结果: {}", final_outcome_index);
        
        Ok(())
    }
    
    /// 评估AI策略
    pub fn evaluate_ai_strategy(
        ctx: Context<EvaluateAIStrategy>,
        strategy_id: String,
        performance_score: u8,
        risk_score: u8,
        evaluation_notes: String
    ) -> Result<()> {
        let ai_strategy = &mut ctx.accounts.ai_strategy;
        
        // 更新策略评估
        ai_strategy.performance_score = Some(performance_score);
        ai_strategy.risk_score = Some(risk_score);
        ai_strategy.evaluation_notes = Some(evaluation_notes);
        ai_strategy.updated_at = Clock::get()?.unix_timestamp;
        
        msg!("✅ AI策略评估成功");
        msg!("📝 策略ID: {}", strategy_id);
        msg!("📊 性能评分: {}", performance_score);
        msg!("⚠️ 风险评分: {}", risk_score);
        
        Ok(())
    }
}

// 上下文定义

/// 初始化程序上下文
#[derive(Accounts)]
pub struct InitializeProgram<'info> {
    #[account(init, payer = signer, space = ProgramState::LEN)]
    pub program_state: Account<'info, ProgramState>,
    
    #[account(mut)]
    pub signer: Signer<'info>,
    
    pub system_program: Program<'info, System>,
}

/// 创建AI策略上下文
#[derive(Accounts)]
pub struct CreateAIStrategy<'info> {
    #[account(init, payer = signer, space = AIStrategy::LEN)]
    pub ai_strategy: Account<'info, AIStrategy>,
    
    #[account(mut)]
    pub signer: Signer<'info>,
    
    pub system_program: Program<'info, System>,
}

/// 创建预测市场上下文
#[derive(Accounts)]
pub struct CreatePredictionMarket<'info> {
    #[account(init, payer = signer, space = PredictionMarket::LEN)]
    pub prediction_market: Account<'info, PredictionMarket>,
    
    #[account(mut)]
    pub signer: Signer<'info>,
    
    pub system_program: Program<'info, System>,
}

/// 执行预测市场交易上下文
#[derive(Accounts)]
pub struct ExecutePredictionTrade<'info> {
    #[account(mut)]
    pub prediction_market: Account<'info, PredictionMarket>,
    
    #[account(mut, seeds = [b"trader", signer.key().as_ref()], bump)]
    pub trader: Account<'info, Trader>,
    
    #[account(mut)]
    pub signer: Signer<'info>,
    
    pub system_program: Program<'info, System>,
}

/// 结算预测市场上下文
#[derive(Accounts)]
pub struct SettlePredictionMarket<'info> {
    #[account(mut)]
    pub prediction_market: Account<'info, PredictionMarket>,
    
    #[account(mut)]
    pub signer: Signer<'info>,
    
    pub system_program: Program<'info, System>,
}

/// 评估AI策略上下文
#[derive(Accounts)]
pub struct EvaluateAIStrategy<'info> {
    #[account(mut)]
    pub ai_strategy: Account<'info, AIStrategy>,
    
    #[account(mut)]
    pub signer: Signer<'info>,
    
    pub system_program: Program<'info, System>,
}

// 数据结构定义

/// 策略参数
#[derive(AnchorDeserialize, AnchorSerialize, Clone, PartialEq, Eq)]
pub struct StrategyParameter {
    pub name: String,
    pub value: String,
    pub data_type: String,
}

/// 程序状态
#[account]
pub struct ProgramState {
    pub name: String,
    pub description: String,
    pub admin: Pubkey,
    pub created_at: i64,
    pub updated_at: i64,
}

impl ProgramState {
    pub const LEN: usize = 8 + 256 + 512 + 32 + 8 + 8;
}

/// AI策略
#[account]
pub struct AIStrategy {
    pub strategy_id: String,
    pub strategy_type: String,
    pub parameters: Vec<StrategyParameter>,
    pub risk_level: u8,
    pub performance_score: Option<u8>,
    pub risk_score: Option<u8>,
    pub evaluation_notes: Option<String>,
    pub creator: Pubkey,
    pub status: String,
    pub created_at: i64,
    pub updated_at: i64,
}

impl AIStrategy {
    pub const LEN: usize = 8 + 64 + 64 + 4 + (4 + (8 + 64 + 64 + 32)) * 10 + 1 + 1 + 1 + 4 + 256 + 32 + 32 + 8 + 8;
}

/// 预测市场
#[account]
pub struct PredictionMarket {
    pub market_id: String,
    pub title: String,
    pub description: String,
    pub outcomes: Vec<String>,
    pub end_time: i64,
    pub settlement_time: Option<i64>,
    pub final_outcome_index: Option<u8>,
    pub creator: Pubkey,
    pub status: String,
    pub liquidity: u64,
    pub trading_volume: u64,
    pub created_at: i64,
}

impl PredictionMarket {
    pub const LEN: usize = 8 + 64 + 128 + 512 + 4 + (4 + 64) * 10 + 8 + 8 + 1 + 32 + 32 + 8 + 8 + 8;
}

/// 交易者
#[account]
pub struct Trader {
    pub pubkey: Pubkey,
    pub total_trades: u64,
    pub total_volume: u64,
    pub created_at: i64,
    pub updated_at: i64,
}

impl Trader {
    pub const LEN: usize = 8 + 32 + 8 + 8 + 8 + 8;
}

/// 错误代码
#[error_code]
pub enum ErrorCode {
    #[msg("Market is not open for trading")]
    MarketNotOpen,
    #[msg("Market has already closed")]
    MarketClosed,
    #[msg("Market is still open")]
    MarketStillOpen,
    #[msg("Invalid outcome index")]
    InvalidOutcome,
    #[msg("Insufficient funds")]
    InsufficientFunds,
    #[msg("Unauthorized")]
    Unauthorized,
    #[msg("Invalid strategy")]
    InvalidStrategy,
    #[msg("Invalid parameter")]
    InvalidParameter,
}

/// 程序事件
#[event]
pub struct AIStrategyCreated {
    pub strategy_id: String,
    pub strategy_type: String,
    pub creator: Pubkey,
    pub risk_level: u8,
    pub created_at: i64,
}

#[event]
pub struct PredictionMarketCreated {
    pub market_id: String,
    pub title: String,
    pub creator: Pubkey,
    pub end_time: i64,
    pub created_at: i64,
}

#[event]
pub struct PredictionTradeExecuted {
    pub market_id: String,
    pub trader: Pubkey,
    pub outcome_index: u8,
    pub amount: u64,
    pub trade_type: String,
    pub executed_at: i64,
}

#[event]
pub struct PredictionMarketSettled {
    pub market_id: String,
    pub final_outcome_index: u8,
    pub settlement_time: i64,
    pub settled_by: Pubkey,
}

#[event]
pub struct AIStrategyEvaluated {
    pub strategy_id: String,
    pub performance_score: u8,
    pub risk_score: u8,
    pub evaluated_by: Pubkey,
    pub evaluated_at: i64,
}