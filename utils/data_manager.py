import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def _ensure_df(obj):
	if obj is None:
		return pd.DataFrame()
	if isinstance(obj, pd.DataFrame):
		return obj.copy()
	try:
		return pd.read_csv(obj)
	except Exception:
		return pd.DataFrame()


def get_sample_datasets(seed=42):
	np.random.seed(seed)
	# Users
	n_users = 1000
	users = pd.DataFrame({
		'user_id': np.arange(1, n_users+1),
		'company': np.random.choice(['Alpha', 'Beta', 'Gamma', 'Delta'], n_users, p=[0.4,0.3,0.2,0.1]),
		'region': np.random.choice(['NA', 'EU', 'APAC', 'LATAM'], n_users),
		'plan': np.random.choice(['Free','Pro','Premium'], n_users, p=[0.6,0.3,0.1]),
		'signup_date': pd.to_datetime('2023-01-01') + pd.to_timedelta(np.random.randint(0,365, n_users), unit='d')
	})

	# Matching events
	n_matches = 5000
	matching_results = pd.DataFrame({
		'match_id': np.arange(1, n_matches+1),
		'user_id': np.random.choice(users['user_id'], n_matches),
		'candidate_id': np.random.randint(1001, 10000, n_matches),
		'score': np.clip(np.random.beta(2,5, n_matches)*100, 0, 100),
		'is_match': np.random.choice([0,1], n_matches, p=[0.2,0.8])
	})

	# Transactions
	n_tx = 10000
	start = datetime.now() - timedelta(days=365)
	transactions = pd.DataFrame({
		'tx_id': np.arange(1, n_tx+1),
		'user_id': np.random.choice(users['user_id'], n_tx),
		'amount': np.round(np.random.exponential(50, n_tx)+5,2),
		'currency': 'USD',
		'status': np.random.choice(['Successful','Failed','Pending','Refunded'], n_tx, p=[0.85,0.05,0.05,0.05]),
		'timestamp': [start + timedelta(seconds=int(x)) for x in np.random.randint(0, 365*24*3600, n_tx)]
	})

	# Monetization: 12 periods of revenue using plain Python datetime objects, spaced by 30 days
	months = [
		datetime.now() - timedelta(days=30 * i)
		for i in range(11, -1, -1)
	]
	monetization = pd.DataFrame({
		'month': [d.strftime('%Y-%m') for d in months],
		'revenue_before': np.round(np.random.uniform(50000, 80000, 12),2),
		'revenue_after': np.round(np.random.uniform(52000, 88000, 12),2)
	})

	# Quality metrics
	quality_metrics = pd.DataFrame({
		'metric': ['accuracy','precision','recall','f1'],
		'value': [np.random.uniform(90,99), np.random.uniform(90,99), np.random.uniform(90,99), np.random.uniform(90,99)]
	})

	return {
		'users': users,
		'matching_results': matching_results,
		'transactions': transactions,
		'monetization': monetization,
		'quality_metrics': quality_metrics
	}


def load_uploaded_files(uploaded):
	datasets = {}
	for k, f in uploaded.items():
		if f is None:
			datasets[k] = pd.DataFrame()
			continue
		try:
			datasets[k] = pd.read_csv(f)
		except Exception:
			datasets[k] = pd.DataFrame()
	return datasets


def validate_and_clean(datasets):
	# Prepare outputs
	cleaned = {}
	dq = {'duplicates_removed': 0, 'missing_filled': 0, 'invalid_removed': 0, 'data_quality_score': 100}

	# Users
	users = _ensure_df(datasets.get('users'))
	before = len(users)
	users = users.drop_duplicates()
	dq['duplicates_removed'] += before - len(users)
	# Fill missing plan with Free
	if 'plan' in users.columns:
		missing = users['plan'].isna().sum()
		users['plan'] = users['plan'].fillna('Free')
		dq['missing_filled'] += missing
	cleaned['users'] = users

	# Matching
	matching = _ensure_df(datasets.get('matching_results'))
	before = len(matching)
	matching = matching.drop_duplicates()
	dq['duplicates_removed'] += before - len(matching)
	# Ensure score numeric
	if 'score' in matching.columns:
		matching['score'] = pd.to_numeric(matching['score'], errors='coerce').fillna(0)
	# Ensure is_match
	if 'is_match' in matching.columns:
		matching['is_match'] = matching['is_match'].astype(int).fillna(0)
	cleaned['matching_results'] = matching

	# Transactions
	transactions = _ensure_df(datasets.get('transactions'))
	before = len(transactions)
	transactions = transactions.drop_duplicates()
	dq['duplicates_removed'] += before - len(transactions)
	# Ensure amount numeric and non-negative
	if 'amount' in transactions.columns:
		transactions['amount'] = pd.to_numeric(transactions['amount'], errors='coerce')
		neg = (transactions['amount'] < 0).sum()
		transactions.loc[transactions['amount'] < 0, 'amount'] = transactions['amount'].abs()
		dq['invalid_removed'] += neg
		missing = transactions['amount'].isna().sum()
		transactions['amount'] = transactions['amount'].fillna(0)
		dq['missing_filled'] += missing
	# status normalization
	if 'status' in transactions.columns:
		transactions['status'] = transactions['status'].fillna('Unknown').astype(str)
	# timestamp parse
	if 'timestamp' in transactions.columns:
		transactions['timestamp'] = pd.to_datetime(transactions['timestamp'], errors='coerce')
		transactions['timestamp'] = transactions['timestamp'].fillna(datetime.now())
	cleaned['transactions'] = transactions

	# Monetization
	monetization = _ensure_df(datasets.get('monetization'))
	if 'revenue_before' in monetization.columns:
		monetization['revenue_before'] = pd.to_numeric(monetization['revenue_before'], errors='coerce').fillna(0)
	if 'revenue_after' in monetization.columns:
		monetization['revenue_after'] = pd.to_numeric(monetization['revenue_after'], errors='coerce').fillna(0)
	cleaned['monetization'] = monetization

	# Quality metrics
	qm = _ensure_df(datasets.get('quality_metrics'))
	cleaned['quality_metrics'] = qm

	# Data quality score simple heuristic
	score = 100 - (dq['duplicates_removed'] * 0.01) - (dq['invalid_removed'] * 0.05)
	score = max(0, min(100, score))
	dq['data_quality_score'] = score

	return cleaned, dq


def compute_kpis(cleaned):
	transactions = cleaned.get('transactions', pd.DataFrame())
	monet = cleaned.get('monetization', pd.DataFrame())
	matching = cleaned.get('matching_results', pd.DataFrame())
	quality = cleaned.get('quality_metrics', pd.DataFrame())

	total_revenue = transactions.loc[transactions['status']=='Successful', 'amount'].sum() if not transactions.empty else 0.0
	revenue_before = monet['revenue_before'].sum() if not monet.empty else total_revenue * 0.95
	revenue_after = monet['revenue_after'].sum() if not monet.empty else total_revenue
	revenue_lift_pct = ((revenue_after - revenue_before) / revenue_before * 100) if revenue_before>0 else 0.0

	# Matching metrics from quality or compute
	if not quality.empty:
		acc = float(quality.loc[quality['metric']=='accuracy', 'value'].iloc[0]) if 'metric' in quality.columns else 0.0
		prec = float(quality.loc[quality['metric']=='precision', 'value'].iloc[0]) if 'metric' in quality.columns else 0.0
		rec = float(quality.loc[quality['metric']=='recall', 'value'].iloc[0]) if 'metric' in quality.columns else 0.0
		f1 = float(quality.loc[quality['metric']=='f1', 'value'].iloc[0]) if 'metric' in quality.columns else 0.0
	else:
		# approximate from matching
		if matching.empty:
			acc = prec = rec = f1 = 0.0
		else:
			tp = ((matching['is_match']==1) & (matching['score']>50)).sum()
			fp = ((matching['is_match']==0) & (matching['score']>50)).sum()
			fn = ((matching['is_match']==1) & (matching['score']<=50)).sum()
			tn = ((matching['is_match']==0) & (matching['score']<=50)).sum()
			acc = (tp+tn) / max(1, tp+tn+fp+fn) * 100
			prec = tp / max(1, tp+fp) * 100
			rec = tp / max(1, tp+fn) * 100
			f1 = 2 * prec * rec / max(1, prec+rec)

	match_success_rate = (matching['is_match'].mean()*100) if not matching.empty else 0.0

	return {
		'total_revenue': float(total_revenue),
		'revenue_before': float(revenue_before),
		'revenue_after': float(revenue_after),
		'revenue_lift_pct': float(revenue_lift_pct),
		'accuracy': float(acc),
		'precision': float(prec),
		'recall': float(rec),
		'f1': float(f1),
		'match_success_rate': float(match_success_rate)
	}


def compute_payment_summary(transactions: pd.DataFrame):
	if transactions is None or transactions.empty:
		return pd.DataFrame(columns=['status','count','pct'])
	df = transactions.copy()
	summary = df.groupby('status').size().reset_index(name='count')
	total = summary['count'].sum()
	summary['pct'] = summary['count'] / total * 100
	return summary


def compute_matching_metrics(matching: pd.DataFrame):
	if matching is None or matching.empty:
		return {}
	# threshold-based conf matrix
	thresh = 50
	tp = ((matching['is_match']==1) & (matching['score']>thresh)).sum()
	fp = ((matching['is_match']==0) & (matching['score']>thresh)).sum()
	fn = ((matching['is_match']==1) & (matching['score']<=thresh)).sum()
	tn = ((matching['is_match']==0) & (matching['score']<=thresh)).sum()
	acc = (tp+tn) / max(1, tp+tn+fp+fn) * 100
	prec = tp / max(1, tp+fp) * 100
	rec = tp / max(1, tp+fn) * 100
	f1 = 2 * prec * rec / max(1, prec+rec)
	cm = pd.DataFrame([[tp, fp],[fn, tn]], columns=['Pred Match','Pred NoMatch'], index=['Actual Match','Actual NoMatch'])
	return {'tp':tp,'fp':fp,'fn':fn,'tn':tn,'accuracy':acc,'precision':prec,'recall':rec,'f1':f1,'confusion_matrix_df':cm}

