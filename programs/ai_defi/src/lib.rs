use anchor_lang::prelude::*;
use anchor_spl::token::TokenAccount;

declare_id!("Fg6PaFpoGXkYsidMpWTK6W2BeZ7FEfcYkg476zPFsLnS");

const DEFAULT_TRUST_SCORE: u16 = 5000;
const MAX_TRUST_SCORE: u16 = 10000;

const PROPOSAL_STATUS_OPEN: u8 = 0;
const PROPOSAL_STATUS_FINALIZED: u8 = 1;

const MARKET_STATUS_OPEN: u8 = 0;
const MARKET_STATUS_SETTLED: u8 = 1;

const TRADE_TYPE_BUY: u8 = 0;
const TRADE_TYPE_SELL: u8 = 1;

const VOTE_NO: u8 = 0;
const VOTE_YES: u8 = 1;

#[program]
pub mod ai_defi {
    use super::*;

    pub fn initialize_program(
        ctx: Context<InitializeProgram>,
        name: String,
        description: String,
        admin: Pubkey,
        trust_oracle: Pubkey,
        governance_mint: Pubkey,
        min_tokens_to_propose: u64,
        min_tokens_to_vote: u64,
        pass_threshold_bps: u16,
    ) -> Result<()> {
        require!(pass_threshold_bps <= 10_000, ErrorCode::InvalidBps);
        require!(ctx.accounts.payer.key() == admin, ErrorCode::Unauthorized);

        let now = Clock::get()?.unix_timestamp;

        let program_state = &mut ctx.accounts.program_state;
        program_state.name = name;
        program_state.description = description;
        program_state.admin = admin;
        program_state.trust_oracle = trust_oracle;
        program_state.governance_mint = governance_mint;
        program_state.min_tokens_to_propose = min_tokens_to_propose;
        program_state.min_tokens_to_vote = min_tokens_to_vote;
        program_state.pass_threshold_bps = pass_threshold_bps;
        program_state.next_strategy_id = 0;
        program_state.next_market_id = 0;
        program_state.next_proposal_id = 0;
        program_state.created_at = now;
        program_state.updated_at = now;
        program_state.bump = ctx.bumps.program_state;

        emit!(ProgramInitialized {
            admin: program_state.admin,
            trust_oracle: program_state.trust_oracle,
            created_at: program_state.created_at,
        });

        Ok(())
    }

    pub fn set_trust_score(ctx: Context<SetTrustScore>, user: Pubkey, score: u16) -> Result<()> {
        require!(score <= MAX_TRUST_SCORE, ErrorCode::InvalidTrustScore);
        require!(
            ctx.accounts.authority.key() == ctx.accounts.program_state.trust_oracle
                || ctx.accounts.authority.key() == ctx.accounts.program_state.admin,
            ErrorCode::Unauthorized
        );

        let now = Clock::get()?.unix_timestamp;

        let trust_score = &mut ctx.accounts.trust_score;
        trust_score.user = user;
        trust_score.score = score;
        trust_score.updated_at = now;
        trust_score.bump = ctx.bumps.trust_score;

        emit!(TrustScoreUpdated {
            user,
            score,
            updated_at: now,
            updated_by: ctx.accounts.authority.key(),
        });

        Ok(())
    }

    pub fn submit_proposal(
        ctx: Context<SubmitProposal>,
        proposal_id: u64,
        title: String,
        description: String,
        voting_period_seconds: i64,
    ) -> Result<()> {
        require!(voting_period_seconds > 0, ErrorCode::InvalidVotingPeriod);

        let program_state = &mut ctx.accounts.program_state;
        require!(
            proposal_id == program_state.next_proposal_id,
            ErrorCode::InvalidProposalId
        );

        if program_state.governance_mint != Pubkey::default()
            && program_state.min_tokens_to_propose > 0
        {
            let token_amount = read_token_amount_optional(
                &program_state.governance_mint,
                &ctx.accounts.governance_token_account,
                &ctx.accounts.proposer.key(),
            )?;
            require!(
                token_amount >= program_state.min_tokens_to_propose,
                ErrorCode::InsufficientTokens
            );
        }

        let now = Clock::get()?.unix_timestamp;
        let voting_ends_at = now
            .checked_add(voting_period_seconds)
            .ok_or(ErrorCode::MathOverflow)?;

        let proposal = &mut ctx.accounts.proposal;
        proposal.proposal_id = proposal_id;
        proposal.proposer = ctx.accounts.proposer.key();
        proposal.title = title;
        proposal.description = description;
        proposal.status = PROPOSAL_STATUS_OPEN;
        proposal.yes_power = 0;
        proposal.no_power = 0;
        proposal.created_at = now;
        proposal.voting_ends_at = voting_ends_at;
        proposal.finalized_at = 0;
        proposal.pass_threshold_bps = program_state.pass_threshold_bps;
        proposal.bump = ctx.bumps.proposal;

        program_state.next_proposal_id = program_state
            .next_proposal_id
            .checked_add(1)
            .ok_or(ErrorCode::MathOverflow)?;
        program_state.updated_at = now;

        emit!(ProposalSubmitted {
            proposal_id,
            proposer: proposal.proposer,
            created_at: now,
            voting_ends_at,
        });

        Ok(())
    }

    pub fn vote_proposal(ctx: Context<VoteProposal>, vote: u8) -> Result<()> {
        require!(vote == VOTE_NO || vote == VOTE_YES, ErrorCode::InvalidVote);

        let program_state = &ctx.accounts.program_state;

        if program_state.governance_mint != Pubkey::default() && program_state.min_tokens_to_vote > 0 {
            let token_amount = read_token_amount_optional(
                &program_state.governance_mint,
                &ctx.accounts.governance_token_account,
                &ctx.accounts.voter.key(),
            )?;
            require!(
                token_amount >= program_state.min_tokens_to_vote,
                ErrorCode::InsufficientTokens
            );
        }

        let now = Clock::get()?.unix_timestamp;

        let proposal = &mut ctx.accounts.proposal;
        require!(proposal.status == PROPOSAL_STATUS_OPEN, ErrorCode::ProposalNotOpen);
        require!(now <= proposal.voting_ends_at, ErrorCode::VotingClosed);

        let trust_score = &mut ctx.accounts.trust_score;
        if trust_score.user == Pubkey::default() {
            trust_score.user = ctx.accounts.voter.key();
            trust_score.score = DEFAULT_TRUST_SCORE;
            trust_score.updated_at = now;
            trust_score.bump = ctx.bumps.trust_score;
        }

        let base_power = if program_state.governance_mint == Pubkey::default() {
            MAX_TRUST_SCORE as u64
        } else {
            read_token_amount_optional(
                &program_state.governance_mint,
                &ctx.accounts.governance_token_account,
                &ctx.accounts.voter.key(),
            )?
        };

        let power = apply_trust_multiplier(base_power, trust_score.score)?;
        require!(power > 0, ErrorCode::InvalidVotePower);

        if vote == VOTE_YES {
            proposal.yes_power = proposal
                .yes_power
                .checked_add(power)
                .ok_or(ErrorCode::MathOverflow)?;
        } else {
            proposal.no_power = proposal
                .no_power
                .checked_add(power)
                .ok_or(ErrorCode::MathOverflow)?;
        }

        let vote_receipt = &mut ctx.accounts.vote_receipt;
        vote_receipt.proposal = proposal.key();
        vote_receipt.voter = ctx.accounts.voter.key();
        vote_receipt.vote = vote;
        vote_receipt.power = power;
        vote_receipt.voted_at = now;
        vote_receipt.bump = ctx.bumps.vote_receipt;

        emit!(ProposalVoted {
            proposal_id: proposal.proposal_id,
            voter: vote_receipt.voter,
            vote,
            power,
            voted_at: now,
        });

        Ok(())
    }

    pub fn finalize_proposal(ctx: Context<FinalizeProposal>) -> Result<()> {
        let now = Clock::get()?.unix_timestamp;

        let proposal = &mut ctx.accounts.proposal;
        require!(proposal.status == PROPOSAL_STATUS_OPEN, ErrorCode::ProposalNotOpen);
        require!(now > proposal.voting_ends_at, ErrorCode::VotingStillOpen);

        let total_power = proposal
            .yes_power
            .checked_add(proposal.no_power)
            .ok_or(ErrorCode::MathOverflow)?;

        let approved = if total_power == 0 {
            false
        } else {
            let yes_bps = (proposal.yes_power as u128)
                .checked_mul(10_000)
                .ok_or(ErrorCode::MathOverflow)?
                .checked_div(total_power as u128)
                .ok_or(ErrorCode::MathOverflow)? as u16;
            yes_bps >= proposal.pass_threshold_bps
        };

        proposal.status = PROPOSAL_STATUS_FINALIZED;
        proposal.approved = approved;
        proposal.finalized_at = now;

        emit!(ProposalFinalized {
            proposal_id: proposal.proposal_id,
            approved,
            finalized_at: now,
            yes_power: proposal.yes_power,
            no_power: proposal.no_power,
        });

        Ok(())
    }

    pub fn create_ai_strategy(
        ctx: Context<CreateAiStrategy>,
        strategy_id: u64,
        strategy_type: String,
        parameters: Vec<StrategyParameter>,
        risk_level: u8,
    ) -> Result<()> {
        let program_state = &mut ctx.accounts.program_state;
        require!(
            strategy_id == program_state.next_strategy_id,
            ErrorCode::InvalidStrategyId
        );

        let now = Clock::get()?.unix_timestamp;

        let ai_strategy = &mut ctx.accounts.ai_strategy;
        ai_strategy.strategy_id = strategy_id;
        ai_strategy.strategy_type = strategy_type;
        ai_strategy.parameters = parameters;
        ai_strategy.risk_level = risk_level;
        ai_strategy.creator = ctx.accounts.creator.key();
        ai_strategy.status = 1;
        ai_strategy.performance_score = 0;
        ai_strategy.risk_score = 0;
        ai_strategy.evaluation_notes = "".to_string();
        ai_strategy.has_evaluation = false;
        ai_strategy.created_at = now;
        ai_strategy.updated_at = now;
        ai_strategy.bump = ctx.bumps.ai_strategy;

        program_state.next_strategy_id = program_state
            .next_strategy_id
            .checked_add(1)
            .ok_or(ErrorCode::MathOverflow)?;
        program_state.updated_at = now;

        emit!(AiStrategyCreated {
            strategy_id,
            creator: ai_strategy.creator,
            created_at: now,
        });

        Ok(())
    }

    pub fn evaluate_ai_strategy(
        ctx: Context<EvaluateAiStrategy>,
        performance_score: u8,
        risk_score: u8,
        evaluation_notes: String,
    ) -> Result<()> {
        let now = Clock::get()?.unix_timestamp;

        let ai_strategy = &mut ctx.accounts.ai_strategy;
        ai_strategy.performance_score = performance_score;
        ai_strategy.risk_score = risk_score;
        ai_strategy.evaluation_notes = evaluation_notes;
        ai_strategy.has_evaluation = true;
        ai_strategy.updated_at = now;

        emit!(AiStrategyEvaluated {
            strategy_id: ai_strategy.strategy_id,
            performance_score,
            risk_score,
            evaluated_by: ctx.accounts.evaluator.key(),
            evaluated_at: now,
        });

        Ok(())
    }

    pub fn create_prediction_market(
        ctx: Context<CreatePredictionMarket>,
        market_id: u64,
        title: String,
        description: String,
        outcomes: Vec<String>,
        end_time: i64,
    ) -> Result<()> {
        let program_state = &mut ctx.accounts.program_state;
        require!(
            market_id == program_state.next_market_id,
            ErrorCode::InvalidMarketId
        );

        let now = Clock::get()?.unix_timestamp;
        require!(end_time > now, ErrorCode::InvalidEndTime);

        let market = &mut ctx.accounts.prediction_market;
        market.market_id = market_id;
        market.title = title;
        market.description = description;
        market.outcomes = outcomes;
        market.end_time = end_time;
        market.creator = ctx.accounts.creator.key();
        market.status = MARKET_STATUS_OPEN;
        market.liquidity = 0;
        market.trading_volume = 0;
        market.final_outcome_index = 0;
        market.has_final_outcome = false;
        market.settlement_time = 0;
        market.created_at = now;
        market.updated_at = now;
        market.bump = ctx.bumps.prediction_market;

        program_state.next_market_id = program_state
            .next_market_id
            .checked_add(1)
            .ok_or(ErrorCode::MathOverflow)?;
        program_state.updated_at = now;

        emit!(PredictionMarketCreated {
            market_id,
            creator: market.creator,
            created_at: now,
            end_time,
        });

        Ok(())
    }

    pub fn execute_prediction_trade(
        ctx: Context<ExecutePredictionTrade>,
        outcome_index: u8,
        amount: u64,
        trade_type: u8,
    ) -> Result<()> {
        require!(trade_type == TRADE_TYPE_BUY || trade_type == TRADE_TYPE_SELL, ErrorCode::InvalidTradeType);

        let now = Clock::get()?.unix_timestamp;

        let market = &mut ctx.accounts.prediction_market;
        require!(market.status == MARKET_STATUS_OPEN, ErrorCode::MarketNotOpen);
        require!(now <= market.end_time, ErrorCode::MarketClosed);

        require!(
            (outcome_index as usize) < market.outcomes.len(),
            ErrorCode::InvalidOutcome
        );

        market.trading_volume = market
            .trading_volume
            .checked_add(amount)
            .ok_or(ErrorCode::MathOverflow)?;
        market.updated_at = now;

        let trader = &mut ctx.accounts.trader;
        if trader.user == Pubkey::default() {
            trader.user = ctx.accounts.signer.key();
            trader.total_trades = 0;
            trader.total_volume = 0;
            trader.created_at = now;
            trader.updated_at = now;
            trader.bump = ctx.bumps.trader;
        }

        trader.total_trades = trader
            .total_trades
            .checked_add(1)
            .ok_or(ErrorCode::MathOverflow)?;
        trader.total_volume = trader
            .total_volume
            .checked_add(amount)
            .ok_or(ErrorCode::MathOverflow)?;
        trader.updated_at = now;

        emit!(PredictionTradeExecuted {
            market_id: market.market_id,
            trader: ctx.accounts.signer.key(),
            outcome_index,
            amount,
            trade_type,
            executed_at: now,
        });

        Ok(())
    }

    pub fn settle_prediction_market(
        ctx: Context<SettlePredictionMarket>,
        final_outcome_index: u8,
    ) -> Result<()> {
        let now = Clock::get()?.unix_timestamp;

        let market = &mut ctx.accounts.prediction_market;
        require!(market.status == MARKET_STATUS_OPEN, ErrorCode::MarketNotOpen);
        require!(now > market.end_time, ErrorCode::MarketStillOpen);
        require!(
            (final_outcome_index as usize) < market.outcomes.len(),
            ErrorCode::InvalidOutcome
        );

        require!(
            ctx.accounts.authority.key() == ctx.accounts.program_state.admin
                || ctx.accounts.authority.key() == market.creator,
            ErrorCode::Unauthorized
        );

        market.status = MARKET_STATUS_SETTLED;
        market.final_outcome_index = final_outcome_index;
        market.has_final_outcome = true;
        market.settlement_time = now;
        market.updated_at = now;

        emit!(PredictionMarketSettled {
            market_id: market.market_id,
            final_outcome_index,
            settlement_time: now,
            settled_by: ctx.accounts.authority.key(),
        });

        Ok(())
    }
}

#[derive(Accounts)]
pub struct InitializeProgram<'info> {
    #[account(mut)]
    pub payer: Signer<'info>,

    #[account(
        init,
        payer = payer,
        space = 8 + ProgramState::INIT_SPACE,
        seeds = [b"program_state"],
        bump
    )]
    pub program_state: Account<'info, ProgramState>,

    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
#[instruction(user: Pubkey)]
pub struct SetTrustScore<'info> {
    #[account(seeds = [b"program_state"], bump = program_state.bump)]
    pub program_state: Account<'info, ProgramState>,

    #[account(mut)]
    pub authority: Signer<'info>,

    #[account(
        init_if_needed,
        payer = authority,
        space = 8 + TrustScore::INIT_SPACE,
        seeds = [b"trust", user.as_ref()],
        bump
    )]
    pub trust_score: Account<'info, TrustScore>,

    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
#[instruction(proposal_id: u64)]
pub struct SubmitProposal<'info> {
    #[account(seeds = [b"program_state"], bump = program_state.bump)]
    pub program_state: Account<'info, ProgramState>,

    #[account(mut)]
    pub proposer: Signer<'info>,

    pub governance_token_account: Option<Account<'info, TokenAccount>>,

    #[account(
        init,
        payer = proposer,
        space = 8 + Proposal::INIT_SPACE,
        seeds = [b"proposal", proposal_id.to_le_bytes().as_ref()],
        bump
    )]
    pub proposal: Account<'info, Proposal>,

    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
pub struct VoteProposal<'info> {
    #[account(seeds = [b"program_state"], bump = program_state.bump)]
    pub program_state: Account<'info, ProgramState>,

    #[account(mut)]
    pub voter: Signer<'info>,

    pub governance_token_account: Option<Account<'info, TokenAccount>>,

    #[account(
        init_if_needed,
        payer = voter,
        space = 8 + TrustScore::INIT_SPACE,
        seeds = [b"trust", voter.key().as_ref()],
        bump
    )]
    pub trust_score: Account<'info, TrustScore>,

    #[account(mut)]
    pub proposal: Account<'info, Proposal>,

    #[account(
        init,
        payer = voter,
        space = 8 + VoteReceipt::INIT_SPACE,
        seeds = [b"vote", proposal.key().as_ref(), voter.key().as_ref()],
        bump
    )]
    pub vote_receipt: Account<'info, VoteReceipt>,

    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
pub struct FinalizeProposal<'info> {
    #[account(mut)]
    pub proposal: Account<'info, Proposal>,
}

#[derive(Accounts)]
#[instruction(strategy_id: u64)]
pub struct CreateAiStrategy<'info> {
    #[account(mut, seeds = [b"program_state"], bump = program_state.bump)]
    pub program_state: Account<'info, ProgramState>,

    #[account(mut)]
    pub creator: Signer<'info>,

    #[account(
        init,
        payer = creator,
        space = 8 + AiStrategy::INIT_SPACE,
        seeds = [b"strategy", strategy_id.to_le_bytes().as_ref()],
        bump
    )]
    pub ai_strategy: Account<'info, AiStrategy>,

    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
pub struct EvaluateAiStrategy<'info> {
    #[account(mut)]
    pub ai_strategy: Account<'info, AiStrategy>,

    pub evaluator: Signer<'info>,
}

#[derive(Accounts)]
#[instruction(market_id: u64)]
pub struct CreatePredictionMarket<'info> {
    #[account(mut, seeds = [b"program_state"], bump = program_state.bump)]
    pub program_state: Account<'info, ProgramState>,

    #[account(mut)]
    pub creator: Signer<'info>,

    #[account(
        init,
        payer = creator,
        space = 8 + PredictionMarket::INIT_SPACE,
        seeds = [b"market", market_id.to_le_bytes().as_ref()],
        bump
    )]
    pub prediction_market: Account<'info, PredictionMarket>,

    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
pub struct ExecutePredictionTrade<'info> {
    #[account(mut)]
    pub prediction_market: Account<'info, PredictionMarket>,

    #[account(mut)]
    pub signer: Signer<'info>,

    #[account(
        init_if_needed,
        payer = signer,
        space = 8 + TraderStats::INIT_SPACE,
        seeds = [b"trader", signer.key().as_ref()],
        bump
    )]
    pub trader: Account<'info, TraderStats>,

    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
pub struct SettlePredictionMarket<'info> {
    #[account(seeds = [b"program_state"], bump = program_state.bump)]
    pub program_state: Account<'info, ProgramState>,

    #[account(mut)]
    pub authority: Signer<'info>,

    #[account(mut)]
    pub prediction_market: Account<'info, PredictionMarket>,
}

#[account]
#[derive(InitSpace)]
pub struct ProgramState {
    #[max_len(64)]
    pub name: String,
    #[max_len(512)]
    pub description: String,
    pub admin: Pubkey,
    pub trust_oracle: Pubkey,
    pub governance_mint: Pubkey,
    pub min_tokens_to_propose: u64,
    pub min_tokens_to_vote: u64,
    pub pass_threshold_bps: u16,
    pub next_strategy_id: u64,
    pub next_market_id: u64,
    pub next_proposal_id: u64,
    pub created_at: i64,
    pub updated_at: i64,
    pub bump: u8,
}

#[account]
#[derive(InitSpace)]
pub struct TrustScore {
    pub user: Pubkey,
    pub score: u16,
    pub updated_at: i64,
    pub bump: u8,
}

#[derive(AnchorSerialize, AnchorDeserialize, Clone, InitSpace)]
pub struct StrategyParameter {
    #[max_len(32)]
    pub name: String,
    #[max_len(64)]
    pub value: String,
    #[max_len(16)]
    pub data_type: String,
}

#[account]
#[derive(InitSpace)]
pub struct AiStrategy {
    pub strategy_id: u64,
    #[max_len(64)]
    pub strategy_type: String,
    #[max_len(10)]
    pub parameters: Vec<StrategyParameter>,
    pub risk_level: u8,
    pub creator: Pubkey,
    pub status: u8,
    pub performance_score: u8,
    pub risk_score: u8,
    #[max_len(256)]
    pub evaluation_notes: String,
    pub has_evaluation: bool,
    pub created_at: i64,
    pub updated_at: i64,
    pub bump: u8,
}

#[account]
#[derive(InitSpace)]
pub struct PredictionMarket {
    pub market_id: u64,
    #[max_len(128)]
    pub title: String,
    #[max_len(512)]
    pub description: String,
    #[max_len(10, 32)]
    pub outcomes: Vec<String>,
    pub end_time: i64,
    pub creator: Pubkey,
    pub status: u8,
    pub liquidity: u64,
    pub trading_volume: u64,
    pub final_outcome_index: u8,
    pub has_final_outcome: bool,
    pub settlement_time: i64,
    pub created_at: i64,
    pub updated_at: i64,
    pub bump: u8,
}

#[account]
#[derive(InitSpace)]
pub struct TraderStats {
    pub user: Pubkey,
    pub total_trades: u64,
    pub total_volume: u64,
    pub created_at: i64,
    pub updated_at: i64,
    pub bump: u8,
}

#[account]
#[derive(InitSpace)]
pub struct Proposal {
    pub proposal_id: u64,
    pub proposer: Pubkey,
    #[max_len(64)]
    pub title: String,
    #[max_len(512)]
    pub description: String,
    pub status: u8,
    pub approved: bool,
    pub yes_power: u64,
    pub no_power: u64,
    pub created_at: i64,
    pub voting_ends_at: i64,
    pub finalized_at: i64,
    pub pass_threshold_bps: u16,
    pub bump: u8,
}

#[account]
#[derive(InitSpace)]
pub struct VoteReceipt {
    pub proposal: Pubkey,
    pub voter: Pubkey,
    pub vote: u8,
    pub power: u64,
    pub voted_at: i64,
    pub bump: u8,
}

#[event]
pub struct ProgramInitialized {
    pub admin: Pubkey,
    pub trust_oracle: Pubkey,
    pub created_at: i64,
}

#[event]
pub struct TrustScoreUpdated {
    pub user: Pubkey,
    pub score: u16,
    pub updated_at: i64,
    pub updated_by: Pubkey,
}

#[event]
pub struct ProposalSubmitted {
    pub proposal_id: u64,
    pub proposer: Pubkey,
    pub created_at: i64,
    pub voting_ends_at: i64,
}

#[event]
pub struct ProposalVoted {
    pub proposal_id: u64,
    pub voter: Pubkey,
    pub vote: u8,
    pub power: u64,
    pub voted_at: i64,
}

#[event]
pub struct ProposalFinalized {
    pub proposal_id: u64,
    pub approved: bool,
    pub finalized_at: i64,
    pub yes_power: u64,
    pub no_power: u64,
}

#[event]
pub struct AiStrategyCreated {
    pub strategy_id: u64,
    pub creator: Pubkey,
    pub created_at: i64,
}

#[event]
pub struct AiStrategyEvaluated {
    pub strategy_id: u64,
    pub performance_score: u8,
    pub risk_score: u8,
    pub evaluated_by: Pubkey,
    pub evaluated_at: i64,
}

#[event]
pub struct PredictionMarketCreated {
    pub market_id: u64,
    pub creator: Pubkey,
    pub end_time: i64,
    pub created_at: i64,
}

#[event]
pub struct PredictionTradeExecuted {
    pub market_id: u64,
    pub trader: Pubkey,
    pub outcome_index: u8,
    pub amount: u64,
    pub trade_type: u8,
    pub executed_at: i64,
}

#[event]
pub struct PredictionMarketSettled {
    pub market_id: u64,
    pub final_outcome_index: u8,
    pub settlement_time: i64,
    pub settled_by: Pubkey,
}

#[error_code]
pub enum ErrorCode {
    #[msg("Unauthorized")]
    Unauthorized,
    #[msg("Invalid basis points")]
    InvalidBps,
    #[msg("Invalid trust score")]
    InvalidTrustScore,
    #[msg("Invalid voting period")]
    InvalidVotingPeriod,
    #[msg("Invalid proposal id")]
    InvalidProposalId,
    #[msg("Proposal not open")]
    ProposalNotOpen,
    #[msg("Voting closed")]
    VotingClosed,
    #[msg("Voting still open")]
    VotingStillOpen,
    #[msg("Invalid vote")]
    InvalidVote,
    #[msg("Invalid vote power")]
    InvalidVotePower,
    #[msg("Missing governance token account")]
    MissingGovernanceTokenAccount,
    #[msg("Invalid governance token account")]
    InvalidGovernanceTokenAccount,
    #[msg("Insufficient tokens")]
    InsufficientTokens,
    #[msg("Math overflow")]
    MathOverflow,
    #[msg("Invalid strategy id")]
    InvalidStrategyId,
    #[msg("Invalid market id")]
    InvalidMarketId,
    #[msg("Invalid end time")]
    InvalidEndTime,
    #[msg("Market not open")]
    MarketNotOpen,
    #[msg("Market closed")]
    MarketClosed,
    #[msg("Market still open")]
    MarketStillOpen,
    #[msg("Invalid outcome")]
    InvalidOutcome,
    #[msg("Invalid trade type")]
    InvalidTradeType,
}

fn read_token_amount_optional<'info>(
    governance_mint: &Pubkey,
    token_account: &Option<Account<'info, TokenAccount>>,
    expected_owner: &Pubkey,
) -> Result<u64> {
    let token_account = token_account
        .as_ref()
        .ok_or(ErrorCode::MissingGovernanceTokenAccount)?;

    if token_account.mint != *governance_mint {
        return err!(ErrorCode::InvalidGovernanceTokenAccount);
    }
    if token_account.owner != *expected_owner {
        return err!(ErrorCode::InvalidGovernanceTokenAccount);
    }

    Ok(token_account.amount)
}

fn apply_trust_multiplier(base_power: u64, trust_score: u16) -> Result<u64> {
    require!(trust_score <= MAX_TRUST_SCORE, ErrorCode::InvalidTrustScore);

    let numerator = (DEFAULT_TRUST_SCORE as u128)
        .checked_add(trust_score as u128)
        .ok_or(ErrorCode::MathOverflow)?;

    let scaled = (base_power as u128)
        .checked_mul(numerator)
        .ok_or(ErrorCode::MathOverflow)?
        .checked_div(MAX_TRUST_SCORE as u128)
        .ok_or(ErrorCode::MathOverflow)?;

    Ok(std::cmp::max(1u64, scaled as u64))
}
