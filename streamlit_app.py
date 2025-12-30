"""
Streamlit UI for NICEIC Electrician Scraper
Upload a CSV with postcodes and scrape electrician data
"""

import streamlit as st
import pandas as pd
from scraper_niceic import NICEICElectricianScraper
import time
from datetime import datetime
import io

# Page configuration
st.set_page_config(
    page_title="NICEIC Electrician Scraper",
    page_icon="🔌",
    layout="wide"
)

# Custom CSS for better UI
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stats-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .success-box {
        background-color: #d4edda;
        padding: 15px;
        border-radius: 5px;
        border-left: 5px solid #28a745;
        margin: 10px 0;
    }
    .error-box {
        background-color: #f8d7da;
        padding: 15px;
        border-radius: 5px;
        border-left: 5px solid #dc3545;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">🔌 NICEIC Electrician Scraper</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Upload a CSV with UK postcodes and fetch certified electrician data</div>', unsafe_allow_html=True)

# Initialize session state
if 'scraped_data' not in st.session_state:
    st.session_state.scraped_data = []
if 'scraping_in_progress' not in st.session_state:
    st.session_state.scraping_in_progress = False
if 'total_postcodes' not in st.session_state:
    st.session_state.total_postcodes = 0
if 'processed_postcodes' not in st.session_state:
    st.session_state.processed_postcodes = 0

# Sidebar for instructions
with st.sidebar:
    st.header("📋 Instructions")
    st.markdown("""
    ### How to Use:
    
    1. **Enter UK Postcode**
       - Type a valid UK postcode
       - Example: SW1A 1AA, E1 6AN, M1 1AE
    
    2. **Click Search**
       - Click the Search button
       - Wait for results to load
    
    3. **View & Download Results**
       - View electricians in the area
       - Download as CSV or Excel
       - See contact details and certifications
    
    ### Data Sources:
    ✅ NICEIC Official Directory
    
    ### Data Extracted:
    - Business Name
    - Address
    - Phone Number
    - Email Address
    - Website
    - Distance (miles)
    - Schemes/Certifications
    - GPS Coordinates
    """)
    
    st.markdown("---")
    st.info("💡 **Tip:** Search for any UK postcode to find NICEIC certified electricians in that area!")

# Main content area - Single search mode only (Bulk CSV Upload tab temporarily hidden)
# tab1, tab2 = st.tabs(["🔍 Single Postcode Search", "📁 Bulk CSV Upload"])
tab1 = st.container()

# TAB 1: Single Postcode Search
with tab1:
    st.markdown("### 🔍 Search by Single Postcode")
    st.caption("Enter a UK postcode to find NICEIC certified electricians in that area")
    
    col_input, col_btn = st.columns([3, 1])
    
    with col_input:
        single_postcode = st.text_input(
            "Enter UK Postcode",
            placeholder="e.g., SW1A 1AA, E1 6AN, M1 1AE",
            help="Enter a valid UK postcode"
        )
    
    with col_btn:
        st.markdown("<div style='margin-top: 30px;'></div>", unsafe_allow_html=True)
        search_single_button = st.button(
            "🔍 Search",
            type="primary",
            use_container_width=True,
            disabled=st.session_state.scraping_in_progress
        )
    
    # Single postcode search logic
    if search_single_button and single_postcode:
        # Validate postcode
        postcode = single_postcode.strip().upper()
        
        if not postcode:
            st.error("❌ Please enter a postcode!")
        else:
            st.session_state.scraping_in_progress = True
            st.session_state.scraped_data = []
            
            st.markdown("---")
            st.info(f"🚀 **Searching NICEIC for postcode:** `{postcode}`\n\nInitializing scraper...")
            
            # Progress indicator
            progress_placeholder = st.empty()
            results_container = st.empty()
            
            try:
                with st.spinner('🔧 Initializing scraper...'):
                    scraper = NICEICElectricianScraper(headless=True)
                
                progress_placeholder.info(f"🔍 **Scraping data for:** `{postcode}`\n\nPlease wait...")
                
                start_time = time.time()
                results = scraper.search_niceic(postcode)
                elapsed_time = time.time() - start_time
                
                # Close scraper
                scraper.close()
                
                progress_placeholder.empty()
                
                if results:
                    # Add metadata to results
                    for record in results:
                        record['searched_postcode'] = postcode
                        record['scraped_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    
                    st.session_state.scraped_data = results
                    
                    # Success message
                    st.success(f"✅ **Found {len(results)} NICEIC certified electrician(s)** in `{postcode}`\n\n⏱️ Search completed in {elapsed_time:.1f} seconds")
                    
                    # Display results
                    st.markdown("### 📊 Search Results")
                    df_results = pd.DataFrame(results)
                    st.dataframe(df_results, use_container_width=True, height=400)
                    
                    # Download buttons
                    st.markdown("### 📥 Download Results")
                    col_dl1, col_dl2, col_dl3 = st.columns([1, 1, 2])
                    
                    with col_dl1:
                        csv_buffer = io.StringIO()
                        df_results.to_csv(csv_buffer, index=False, encoding='utf-8-sig')
                        csv_data = csv_buffer.getvalue()
                        
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv_data,
                            file_name=f"niceic_{postcode.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    
                    with col_dl2:
                        excel_buffer = io.BytesIO()
                        df_results.to_excel(excel_buffer, index=False, engine='openpyxl')
                        excel_data = excel_buffer.getvalue()
                        
                        st.download_button(
                            label="📥 Download Excel",
                            data=excel_data,
                            file_name=f"niceic_{postcode.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )
                    
                    # Summary stats
                    st.markdown("### 📊 Summary")
                    col_sum1, col_sum2, col_sum3, col_sum4 = st.columns(4)
                    
                    with col_sum1:
                        st.metric("Total Found", len(df_results))
                    with col_sum2:
                        with_phone = df_results['phone'].notna().sum()
                        st.metric("With Phone", with_phone)
                    with col_sum3:
                        with_email = df_results['email'].notna().sum()
                        st.metric("With Email", with_email)
                    with col_sum4:
                        with_website = df_results['website'].notna().sum()
                        st.metric("With Website", with_website)
                else:
                    st.warning(f"⚠️ **No results found** for postcode `{postcode}`\n\nTry:\n- Checking if the postcode is correct\n- Trying a nearby postcode\n- Verifying the postcode format (e.g., SW1A 1AA)")
                
                st.session_state.scraping_in_progress = False
                
            except Exception as e:
                st.session_state.scraping_in_progress = False
                st.error(f"❌ **Error:** {str(e)}")
    
    elif search_single_button and not single_postcode:
        st.error("❌ Please enter a postcode to search!")
    
    # Show example postcodes
    with st.expander("📝 Example UK Postcodes"):
        st.markdown("""
        - **London:** SW1A 1AA, E1 6AN, W1A 0AX
        - **Manchester:** M1 1AE, M2 1BB
        - **Birmingham:** B1 1AA, B2 4QA
        - **Leeds:** LS1 1AA, LS2 7EE
        - **Liverpool:** L1 1AA, L2 2DH
        - **Edinburgh:** EH1 1AA, EH2 2AD
        - **Glasgow:** G1 1AA, G2 1DY
        - **Cardiff:** CF10 1AA, CF11 6AN
        """)

# TAB 2: Bulk CSV Upload (TEMPORARILY HIDDEN)
# with tab2:
if False:  # Temporarily disabled
    st.markdown("### 📁 Upload CSV File")
    st.caption("Upload a CSV file containing multiple UK postcodes for batch processing")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Choose a CSV file containing UK postcodes",
            type=['csv'],
            help="File must contain a 'Postcode' column"
        )
    
    with col2:
        max_postcodes = st.number_input(
            "Max postcodes to process",
            min_value=1,
            max_value=100000,
            value=100,
            help="Set how many postcodes to scrape (processes in background)"
        )
    
    # Process uploaded file
    if uploaded_file is not None:
        try:
            # Get file size for user feedback
            file_size = uploaded_file.size / (1024 * 1024)  # Convert to MB
            
            # Create a status container for processing updates
            status_container = st.empty()
            
            # Show file info with estimated time
            if file_size > 100:
                status_container.info(f"📦 Large file detected: **{file_size:.1f} MB**\n\n⏳ Estimated processing time: **1-3 minutes**\n\n🔄 Please wait while we load your file...")
            elif file_size > 10:
                status_container.info(f"📦 File size: **{file_size:.1f} MB**\n\n⏳ Estimated time: **30-60 seconds**\n\n🔄 Processing...")
            else:
                status_container.info(f"📦 File size: **{file_size:.2f} MB**\n\n🔄 Loading file...")
            
            # Show loading animation while reading large CSV files
            with st.spinner('🔄 Reading CSV data... Please do not close this window...'):
                # Read CSV
                df = pd.read_csv(uploaded_file)
            
            # Clear status message and show success
            status_container.empty()
            
            # Display file info with celebration
            st.success(f"✅ **File loaded successfully!**\n\n📊 Total rows: **{len(df):,}**\n\n⏱️ Loaded in: **{file_size/50:.1f}s** (approx)")
            
            # Check for postcode column
            postcode_column = None
            for col in df.columns:
                if col.lower() in ['postcode', 'postcodes', 'post code', 'post_code']:
                    postcode_column = col
                    break
            
            if postcode_column is None:
                st.error("❌ Error: No 'Postcode' column found in CSV. Please ensure your CSV has a column named 'Postcode'.")
                st.info("**Available columns:** " + ", ".join(df.columns.tolist()))
            else:
                # Extract postcodes with loading indicator and progress
                extraction_status = st.empty()
                extraction_status.info("🔍 **Analyzing data...**\n\nExtracting unique postcodes from your file...")
                
                with st.spinner('Processing postcodes...'):
                    # Get total unique postcodes
                    all_postcodes = df[postcode_column].dropna().unique().tolist()
                    total_unique = len(all_postcodes)
                    
                    # Limit to max_postcodes
                    postcodes = all_postcodes[:max_postcodes]
                    st.session_state.total_postcodes = len(postcodes)
                
                extraction_status.empty()
                
                # Show results with nice formatting
                if total_unique > max_postcodes:
                    st.info(f"📍 **Found {total_unique:,} unique postcodes** in your file!\n\n✂️ Limited to first **{len(postcodes):,}** postcodes (as per max setting)\n\n💡 Increase 'Max postcodes' to process more")
                else:
                    st.info(f"📍 **Found {len(postcodes):,} unique postcode(s)** ready to process!")
                
                # Display sample postcodes
                with st.expander("🔍 View Sample Postcodes"):
                    st.write(postcodes[:20])
                
                # Start scraping button
                st.markdown("---")
                
                col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 2])
                
                with col_btn1:
                    start_button = st.button(
                        "🚀 Start Scraping",
                        type="primary",
                        disabled=st.session_state.scraping_in_progress,
                        use_container_width=True
                    )
                
                with col_btn2:
                    if st.button("🔄 Reset", use_container_width=True):
                        st.session_state.scraped_data = []
                        st.session_state.processed_postcodes = 0
                        st.rerun()
                
                # Scraping logic
                if start_button:
                    st.session_state.scraping_in_progress = True
                    st.session_state.scraped_data = []
                    st.session_state.processed_postcodes = 0
                    
                    # Show scraping started message
                    st.markdown("---")
                    st.info("🚀 **Scraping Started!**\n\nInitializing browser and connecting to NICEIC...")
                    
                    # Progress tracking
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    # Stats display
                    col_stat1, col_stat2, col_stat3 = st.columns(3)
                    with col_stat1:
                        stat_processed = st.empty()
                    with col_stat2:
                        stat_found = st.empty()
                    with col_stat3:
                        stat_rate = st.empty()
                    
                    # Live results table
                    st.markdown("### 📊 Live Results")
                    st.caption("Results will appear here as they are scraped in real-time...")
                    results_placeholder = st.empty()
                    
                    # Initialize scraper (always runs in headless/background mode)
                    try:
                        with st.spinner('🔧 Initializing scraper... Please wait...'):
                            scraper = NICEICElectricianScraper(headless=True)
                        
                        start_time = time.time()
                        total_records_found = 0
                        
                        # Process each postcode
                        for idx, postcode in enumerate(postcodes):
                            try:
                                # Update status with scraping-specific message
                                elapsed = time.time() - start_time
                                est_remaining = (elapsed / (idx + 1)) * (len(postcodes) - idx - 1) if idx > 0 else 0
                                status_text.markdown(f"🔍 **Scraping NICEIC data for:** `{postcode}`\n\n⏳ Progress: {idx + 1}/{len(postcodes)} postcodes | 🎯 Found: {total_records_found} records | ⏱️ ETA: {est_remaining:.0f}s")
                                
                                # Scrape data for this postcode
                                results = scraper.search_niceic(postcode)
                                
                                if results:
                                    # Add postcode to each record
                                    for record in results:
                                        record['searched_postcode'] = postcode
                                        record['scraped_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                    
                                    st.session_state.scraped_data.extend(results)
                                    total_records_found += len(results)
                                
                                # 🔥 UPDATE TABLE LIVE - Show results immediately after each postcode
                                if st.session_state.scraped_data:
                                    df_results = pd.DataFrame(st.session_state.scraped_data)
                                    results_placeholder.dataframe(
                                        df_results,
                                        use_container_width=True,
                                        height=400
                                    )
                                else:
                                    results_placeholder.info("⏳ No results yet for this postcode... Moving to next one...")
                                
                                # Update progress
                                st.session_state.processed_postcodes = idx + 1
                                progress = (idx + 1) / len(postcodes)
                                progress_bar.progress(progress)
                                
                                # Update stats
                                elapsed_time = time.time() - start_time
                                rate = (st.session_state.processed_postcodes / elapsed_time) * 60 if elapsed_time > 0 else 0
                                
                                stat_processed.markdown(f'<div class="stats-box"><h3>{st.session_state.processed_postcodes}</h3><p>Postcodes Processed</p></div>', unsafe_allow_html=True)
                                stat_found.markdown(f'<div class="stats-box"><h3>{total_records_found}</h3><p>Records Found</p></div>', unsafe_allow_html=True)
                                stat_rate.markdown(f'<div class="stats-box"><h3>{rate:.1f}</h3><p>Postcodes/min</p></div>', unsafe_allow_html=True)
                                
                                # Small delay between postcodes
                                time.sleep(1)
                                
                            except Exception as e:
                                st.warning(f"⚠️ Error processing {postcode}: {str(e)}")
                                continue
                        
                        # Close scraper
                        with st.spinner('🔧 Closing browser and cleaning up...'):
                            scraper.close()
                        
                        # Final update
                        progress_bar.progress(1.0)
                        status_text.markdown("✅ **Scraping Complete!** All data has been fetched successfully!")
                        
                        st.session_state.scraping_in_progress = False
                        
                        # Calculate average results per postcode
                        avg_per_postcode = total_records_found / st.session_state.processed_postcodes if st.session_state.processed_postcodes > 0 else 0
                        
                        # Success message with detailed stats
                        st.markdown(f'<div class="success-box">🎉 <strong>Scraping Complete!</strong><br><br>📊 <strong>Stats:</strong><br>• Processed: {st.session_state.processed_postcodes} postcodes<br>• Found: {total_records_found} electrician records<br>• Average: {avg_per_postcode:.1f} records per postcode<br>• Time: {elapsed_time:.1f} seconds<br>• Speed: {rate:.1f} postcodes/min</div>', unsafe_allow_html=True)
                        
                    except Exception as e:
                        st.session_state.scraping_in_progress = False
                        st.markdown(f'<div class="error-box">❌ <strong>Error:</strong> {str(e)}</div>', unsafe_allow_html=True)
                
                # Display results and download option
                if st.session_state.scraped_data:
                    st.markdown("---")
                    st.markdown("### 📥 Download Results")
                    
                    df_final = pd.DataFrame(st.session_state.scraped_data)
                    
                    # Remove duplicates
                    original_count = len(df_final)
                    df_final = df_final.drop_duplicates(
                        subset=['business_name', 'phone', 'email'],
                        keep='first'
                    )
                    removed_count = original_count - len(df_final)
                    
                    if removed_count > 0:
                        st.info(f"🔄 Removed {removed_count} duplicate record(s). Total unique records: {len(df_final)}")
                    
                    # Display final results table
                    st.dataframe(df_final, use_container_width=True, height=400)
                    
                    # Download buttons
                    col_dl1, col_dl2, col_dl3 = st.columns([1, 1, 2])
                    
                    with col_dl1:
                        # CSV Download
                        csv_buffer = io.StringIO()
                        df_final.to_csv(csv_buffer, index=False, encoding='utf-8-sig')
                        csv_data = csv_buffer.getvalue()
                        
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv_data,
                            file_name=f"niceic_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    
                    with col_dl2:
                        # Excel Download
                        excel_buffer = io.BytesIO()
                        df_final.to_excel(excel_buffer, index=False, engine='openpyxl')
                        excel_data = excel_buffer.getvalue()
                        
                        st.download_button(
                            label="📥 Download Excel",
                            data=excel_data,
                            file_name=f"niceic_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )
                    
                    # Display summary statistics
                    st.markdown("### 📊 Summary Statistics")
                    col_sum1, col_sum2, col_sum3, col_sum4 = st.columns(4)
                    
                    with col_sum1:
                        st.metric("Total Records", len(df_final))
                    with col_sum2:
                        st.metric("Unique Businesses", df_final['business_name'].nunique())
                    with col_sum3:
                        with_phone = df_final['phone'].notna().sum()
                        st.metric("With Phone", with_phone)
                    with col_sum4:
                        with_email = df_final['email'].notna().sum()
                        st.metric("With Email", with_email)
    
        except Exception as e:
            st.error(f"❌ Error reading CSV file: {str(e)}")
            st.info("Please ensure your CSV file is properly formatted and not corrupted.")
    
    else:
        # Welcome screen
        st.info("👆 Please upload a CSV file to get started")
        
        # Sample CSV download
        st.markdown("### 📝 Sample CSV Format")
        sample_df = pd.DataFrame({
            'Postcode': ['SW1A 1AA', 'E1 6AN', 'M1 1AE', 'B1 1AA', 'L1 1AA']
        })
        
        st.dataframe(sample_df, use_container_width=True)
        
        # Download sample CSV
        csv_sample = sample_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Sample CSV",
            data=csv_sample,
            file_name="sample_postcodes.csv",
            mime="text/csv"
        )

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 20px;">
    <p>🔌 NICEIC Electrician Scraper | Data from <a href="https://www.niceic.com/browse-tradespeople/" target="_blank">niceic.com</a></p>
    <p><small>All electricians are NICEIC certified and verified professionals</small></p>
</div>
""", unsafe_allow_html=True)

