## Importing libraries and files
from crewai import Task

from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from tools import search_tool, read_data_tool

## Creating a task to help solve user's query
analyze_financial_document = Task(
    description="""Analyze the financial document to address the user's query: {query}
    
    IMPORTANT: The financial document is located at: data/TSLA-Q2-2025-Update.pdf
    You should reference this document in your analysis.
    
    Your analysis should include:
    1. Read and process the financial document thoroughly
    2. Extract key financial metrics, ratios, and performance indicators
    3. Identify trends, patterns, and significant changes in financial data
    4. Provide insights relevant to the user's specific query
    5. Search for additional market context if needed
    6. Deliver a comprehensive, professional financial analysis""",

    expected_output="""Provide a detailed financial analysis report including:
    - Executive Summary of key findings
    - Financial metrics analysis (revenue, profit, growth rates, etc.)
    - Key performance indicators and ratios
    - Market context and industry comparisons
    - Specific insights addressing the user's query
    - Professional recommendations based on the analysis
    - Risk factors and considerations
    - Supporting data and evidence from the document""",

    agent=financial_analyst,
    tools=[],
    async_execution=False,
)

## Creating an investment analysis task
investment_analysis = Task(
    description="""Provide comprehensive investment analysis based on the financial document and user query: {query}
    
    Your investment analysis should include:
    1. Analyze financial performance and key metrics
    2. Evaluate investment opportunities and risks
    3. Consider market conditions and industry trends
    4. Provide specific investment recommendations
    5. Assess portfolio allocation strategies
    6. Include risk-return analysis""",

    expected_output="""Provide a detailed investment analysis including:
    - Investment thesis and key arguments
    - Financial performance evaluation
    - Valuation analysis and price targets
    - Risk assessment and mitigation strategies
    - Specific buy/hold/sell recommendations
    - Portfolio allocation suggestions
    - Market timing considerations
    - Supporting financial data and analysis""",

    agent=investment_advisor,
    tools=[],
    async_execution=False,
)

## Creating a risk assessment task
risk_assessment = Task(
    description="""Conduct comprehensive risk assessment based on the financial document and user query: {query}
    
    Your risk assessment should include:
    1. Identify and analyze various risk factors
    2. Quantify potential risks and their impact
    3. Evaluate risk management strategies
    4. Consider regulatory and compliance risks
    5. Assess market and operational risks
    6. Provide risk mitigation recommendations""",

    expected_output="""Provide a detailed risk assessment including:
    - Risk identification and categorization
    - Risk quantification and impact analysis
    - Risk probability assessment
    - Risk management strategies and controls
    - Regulatory compliance considerations
    - Risk monitoring and reporting recommendations
    - Risk tolerance and appetite analysis
    - Mitigation action plans""",

    agent=risk_assessor,
    tools=[],
    async_execution=False,
)

    
verification = Task(
    description="""Verify and validate the uploaded document to ensure it contains relevant financial data.
    
    Your verification should include:
    1. Check if the document is a valid financial document
    2. Verify document format and readability
    3. Identify key financial sections and data
    4. Validate document authenticity and completeness
    5. Confirm document relevance to financial analysis""",

    expected_output="""Provide a document verification report including:
    - Document type and format validation
    - Financial content identification
    - Data completeness assessment
    - Document authenticity verification
    - Relevance to financial analysis
    - Quality and readability assessment
    - Recommendations for document processing""",

    agent=verifier,
    tools=[],
    async_execution=False
)