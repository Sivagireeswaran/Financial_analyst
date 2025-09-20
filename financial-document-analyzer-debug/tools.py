## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

from langchain_community.document_loaders import PyPDFLoader
from langchain.tools import tool

## Creating search tool (simplified for now)
@tool
def search_tool(query: str) -> str:
    """Search the web for information"""
    return f"Search results for: {query}"

## Creating custom pdf reader tool
@tool
def read_data_tool(path: str = 'data/TSLA-Q2-2025-Update.pdf') -> str:
    """Tool to read data from a pdf file from a path

    Args:
        path (str, optional): Path of the pdf file. Defaults to 'data/TSLA-Q2-2025-Update.pdf'.

    Returns:
        str: Full Financial Document file
    """
    try:
        # Load PDF using PyPDFLoader
        loader = PyPDFLoader(path)
        docs = loader.load()

        full_report = ""
        for data in docs:
            # Clean and format the financial document data
            content = data.page_content
            
            # Remove extra whitespaces and format properly
            while "\n\n" in content:
                content = content.replace("\n\n", "\n")
                
            full_report += content + "\n"
            
        return full_report
    except Exception as e:
        return f"Error reading PDF file: {str(e)}"

## Creating a class wrapper for backward compatibility
class FinancialDocumentTool:
    read_data_tool = read_data_tool

## Creating Investment Analysis Tool
class InvestmentTool:
    @staticmethod
    def analyze_investment_tool(financial_document_data):
        """Analyze financial document for investment opportunities"""
        # Process and analyze the financial document data
        processed_data = financial_document_data
        
        # Clean up the data format
        i = 0
        while i < len(processed_data):
            if processed_data[i:i+2] == "  ":  # Remove double spaces
                processed_data = processed_data[:i] + processed_data[i+1:]
            else:
                i += 1
                
        # Basic investment analysis based on document content
        analysis = f"Investment Analysis:\n"
        analysis += f"Document length: {len(processed_data)} characters\n"
        analysis += f"Key financial metrics analysis based on document content\n"
        analysis += f"Recommendation: Review document for specific financial ratios and performance indicators\n"
        
        return analysis

## Creating Risk Assessment Tool
class RiskTool:
    @staticmethod
    def create_risk_assessment_tool(financial_document_data):
        """Create risk assessment based on financial document"""
        # Basic risk assessment based on document content
        assessment = f"Risk Assessment:\n"
        assessment += f"Document analyzed: {len(financial_document_data)} characters\n"
        assessment += f"Risk factors to consider: Market volatility, regulatory changes, competitive landscape\n"
        assessment += f"Recommendation: Conduct thorough due diligence before making investment decisions\n"
        
        return assessment