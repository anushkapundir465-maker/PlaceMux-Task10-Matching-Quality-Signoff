import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
from utils.data_manager import (
	get_sample_datasets,
	load_uploaded_files,
	validate_and_clean,
	compute_kpis,
	compute_payment_summary,
	compute_matching_metrics,
)


st.set_page_config(page_title="PlaceMux – Matching Quality Sign-off", layout="wide")


@st.cache_data
def load_data_from_upload(uploaded_files):
	return load_uploaded_files(uploaded_files)


@st.cache_data
def generate_sample(seed=42):
	return get_sample_datasets(seed)


def sidebar_data_source():
	st.sidebar.header("Data Source")
	source = st.sidebar.radio("Choose data source:", ["Sample Data", "Upload CSV Files"])
	uploaded = {}
	if source == "Upload CSV Files":
		st.sidebar.write("Upload required CSV files (optional, falls back to sample data)")
		uploaded['users'] = st.sidebar.file_uploader("users.csv", type=['csv'])
		uploaded['matching_results'] = st.sidebar.file_uploader("matching_results.csv", type=['csv'])
		uploaded['monetization'] = st.sidebar.file_uploader("monetization.csv", type=['csv'])
		uploaded['quality_metrics'] = st.sidebar.file_uploader("quality_metrics.csv", type=['csv'])
		uploaded['transactions'] = st.sidebar.file_uploader("transactions.csv", type=['csv'])
	return source, uploaded


def status_message(msg, success=True):
	if success:
		st.success(msg)
	else:
		st.warning(msg)


def main():
	st.title("PlaceMux — Matching Quality Sign-off (Phase 2 Task 10)")
	st.markdown("A production-oriented dashboard demonstrating matching quality, payments, and monetization impact.")

	source, uploaded = sidebar_data_source()

	col1, col2, col3 = st.columns([1, 2, 1])
	with col2:
		if st.button("Refresh Dashboard"):
			status_message("Dashboard refreshed successfully.")
		if st.button("Generate New Sample Data"):
			st.session_state['sample_seed'] = np.random.randint(0, 100000)
			status_message("New sample data generated.")

	use_uploaded = any(v is not None for v in uploaded.values())
	try:
		if source == "Upload CSV Files" and use_uploaded:
			datasets = load_data_from_upload(uploaded)
			status_message("Using uploaded data.")
		else:
			seed = st.session_state.get('sample_seed', 42)
			datasets = generate_sample(seed)
			status_message("Using generated sample data.")
	except Exception as e:
		st.warning("Problem loading data — falling back to generated sample data.")
		datasets = generate_sample(42)

	# Validate and clean
	cleaned, data_quality = validate_and_clean(datasets)

	# KPIs
	kpis = compute_kpis(cleaned)

	# Top KPI cards
	kcol1, kcol2, kcol3, kcol4, kcol5 = st.columns(5)
	kcol1.metric("Total Revenue", f"${kpis['total_revenue']:,.2f}")
	kcol2.metric("Revenue Lift %", f"{kpis['revenue_lift_pct']:.2f}%")
	kcol3.metric("Matching Accuracy", f"{kpis['accuracy']:.2f}%")
	kcol4.metric("F1 Score", f"{kpis['f1']:.2f}%")
	kcol5.metric("Match Success Rate", f"{kpis['match_success_rate']:.2f}%")

	st.markdown("---")

	# Left: Payment Monitoring
	pcol1, pcol2 = st.columns([2, 3])
	with pcol1:
		st.header("Payment Monitoring")
		payment_summary = compute_payment_summary(cleaned['transactions'])
		st.write(payment_summary[['status', 'count', 'pct']])
		st.pyplot(payment_summary.plot.pie(y='count', labels=payment_summary['status'], autopct='%1.1f%%').figure)

	with pcol2:
		st.header("Matching Quality")
		metrics = compute_matching_metrics(cleaned['matching_results'])
		st.write(metrics)
		st.subheader("Confusion Matrix")
		st.write(metrics.get('confusion_matrix_df'))

	st.markdown("---")

	# Monetization
	st.header("Monetization Impact")
	monet = cleaned.get('monetization')
	if monet is not None and not monet.empty:
		st.write(monet.head())
	st.write("Revenue Before:", f"${kpis['revenue_before']:,.2f}")
	st.write("Revenue After:", f"${kpis['revenue_after']:,.2f}")
	st.write("Revenue Lift %:", f"{kpis['revenue_lift_pct']:.2f}%")

	st.markdown("---")

	# Data validation summary
	st.header("Data Validation")
	st.write(f"Duplicate rows removed: {data_quality['duplicates_removed']}")
	st.write(f"Missing values filled: {data_quality['missing_filled']}")
	st.write(f"Invalid records removed: {data_quality['invalid_removed']}")
	st.progress(int(data_quality['data_quality_score']))
	st.write(f"Data Quality Score: {data_quality['data_quality_score']:.1f}")

	st.markdown("---")

	# Quality Sign-off
	st.header("Quality Sign-off")
	signoff_ok = (
		(kpis['accuracy'] >= 95) and
		(kpis['precision'] >= 95) and
		(kpis['recall'] >= 95) and
		(kpis['revenue_lift_pct'] >= 0)
	)
	if signoff_ok:
		st.success("Quality Sign-off Approved")
	else:
		st.error("Further Review Required")
		reasons = []
		if kpis['accuracy'] < 95:
			reasons.append(f"Low accuracy: {kpis['accuracy']:.2f}%")
		if kpis['precision'] < 95:
			reasons.append(f"Low precision: {kpis['precision']:.2f}%")
		if kpis['recall'] < 95:
			reasons.append(f"Low recall: {kpis['recall']:.2f}%")
		if kpis['revenue_lift_pct'] < 0:
			reasons.append(f"Negative revenue lift: {kpis['revenue_lift_pct']:.2f}%")
		st.write("Reasons:")
		for r in reasons:
			st.write("- ", r)

	st.markdown("---")

	# Exports
	st.header("Export Reports")
	try:
		csv_kpis = pd.DataFrame([kpis])
		st.download_button("Download KPI CSV", csv_kpis.to_csv(index=False), file_name='kpis.csv')
		st.download_button("Download Matching Results", cleaned['matching_results'].to_csv(index=False), file_name='matching_results_clean.csv')
		st.download_button("Download Transactions", cleaned['transactions'].to_csv(index=False), file_name='transactions_clean.csv')
	except Exception:
		st.warning("Export failed — some datasets may be empty.")

	st.sidebar.markdown(f"Last Updated: {datetime.utcnow().isoformat()} UTC")


if __name__ == '__main__':
	main()

