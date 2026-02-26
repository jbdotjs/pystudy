#!/usr/bin/env python3
"""
Project: Data Analyzer
======================

A comprehensive data analysis tool that demonstrates:
- CSV and JSON data processing
- Statistical calculations and analysis
- Data visualization (text-based)
- Data cleaning and transformation
- Advanced data structures (collections)
- Command-line interface with subcommands
- Error handling and validation
- Export functionality
"""

import csv
import json
import statistics
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple
from collections import defaultdict, Counter, namedtuple
from dataclasses import dataclass, field
import argparse
import sys
from datetime import datetime, date
import re
from decimal import Decimal, InvalidOperation

# ============================================================================
# DATA STRUCTURES AND MODELS
# ============================================================================

@dataclass
class ColumnInfo:
    """Information about a data column."""
    name: str
    data_type: str
    null_count: int = 0
    unique_count: int = 0
    sample_values: List[Any] = field(default_factory=list)

@dataclass
class DataSummary:
    """Summary statistics for a dataset."""
    total_rows: int
    total_columns: int
    columns: Dict[str, ColumnInfo]
    memory_usage: int
    data_types: Dict[str, int] = field(default_factory=dict)

# Named tuple for statistical results
StatResult = namedtuple('StatResult', ['mean', 'median', 'mode', 'std_dev', 'min_val', 'max_val'])

class DataAnalyzer:
    """Main data analysis class."""

    def __init__(self):
        """Initialize the data analyzer."""
        self.data: List[Dict[str, Any]] = []
        self.columns: List[str] = []
        self.filename: Optional[str] = None

    # ============================================================================
    # DATA LOADING AND PARSING
    # ============================================================================

    def load_csv(self, filename: str, delimiter: str = ',', encoding: str = 'utf-8') -> None:
        """Load data from CSV file."""
        try:
            file_path = Path(filename)
            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {filename}")

            with open(file_path, 'r', encoding=encoding, newline='') as f:
                # Detect if file has headers
                sample = f.read(1024)
                f.seek(0)
                sniffer = csv.Sniffer()
                has_header = sniffer.has_header(sample)

                reader = csv.DictReader(f, delimiter=delimiter) if has_header else csv.reader(f, delimiter=delimiter)

                if has_header:
                    self.data = list(reader)
                    self.columns = list(reader.fieldnames) if reader.fieldnames else []
                else:
                    # Create generic column names
                    rows = list(reader)
                    if rows:
                        num_cols = len(rows[0])
                        self.columns = [f"Column_{i+1}" for i in range(num_cols)]
                        self.data = [dict(zip(self.columns, row)) for row in rows]

            self.filename = filename
            print(f"✓ Loaded {len(self.data)} rows from {filename}")

        except Exception as e:
            raise ValueError(f"Error loading CSV file: {e}")

    def load_json(self, filename: str, encoding: str = 'utf-8') -> None:
        """Load data from JSON file."""
        try:
            file_path = Path(filename)
            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {filename}")

            with open(file_path, 'r', encoding=encoding) as f:
                raw_data = json.load(f)

            # Handle different JSON structures
            if isinstance(raw_data, list):
                if all(isinstance(item, dict) for item in raw_data):
                    self.data = raw_data
                    # Get all unique keys as columns
                    all_keys = set()
                    for item in self.data:
                        all_keys.update(item.keys())
                    self.columns = sorted(list(all_keys))
                else:
                    raise ValueError("JSON array must contain objects")
            elif isinstance(raw_data, dict):
                # Convert single object to list
                self.data = [raw_data]
                self.columns = list(raw_data.keys())
            else:
                raise ValueError("JSON must be an object or array of objects")

            self.filename = filename
            print(f"✓ Loaded {len(self.data)} rows from {filename}")

        except Exception as e:
            raise ValueError(f"Error loading JSON file: {e}")

    def create_sample_data(self) -> None:
        """Create sample data for demonstration."""
        sample_data = [
            {"name": "Alice", "age": 25, "salary": 50000, "department": "Engineering", "join_date": "2020-01-15"},
            {"name": "Bob", "age": 30, "salary": 55000, "department": "Engineering", "join_date": "2019-03-22"},
            {"name": "Charlie", "age": 35, "salary": 60000, "department": "Marketing", "join_date": "2018-06-10"},
            {"name": "Diana", "age": 28, "salary": 52000, "department": "Sales", "join_date": "2021-02-01"},
            {"name": "Eve", "age": 32, "salary": 58000, "department": "Engineering", "join_date": "2017-11-30"},
            {"name": "Frank", "age": 29, "salary": 53000, "department": "Marketing", "join_date": "2020-08-15"},
            {"name": "Grace", "age": 27, "salary": 51000, "department": "Sales", "join_date": "2022-01-10"},
            {"name": "Henry", "age": 33, "salary": 59000, "department": "Engineering", "join_date": "2016-12-05"},
            {"name": "Ivy", "age": 26, "salary": 49000, "department": "HR", "join_date": "2021-07-20"},
            {"name": "Jack", "age": 31, "salary": 57000, "department": "Marketing", "join_date": "2019-09-12"}
        ]

        self.data = sample_data
        self.columns = list(sample_data[0].keys())
        self.filename = "sample_data"
        print(f"✓ Created sample dataset with {len(self.data)} rows")

    # ============================================================================
    # DATA TYPE DETECTION AND CONVERSION
    # ============================================================================

    def detect_data_type(self, values: List[str]) -> str:
        """Detect the most likely data type for a column."""
        # Remove None/empty values for type detection
        clean_values = [v for v in values if v is not None and str(v).strip()]

        if not clean_values:
            return "null"

        # Test for different types
        type_tests = [
            (self._is_integer, "integer"),
            (self._is_float, "float"),
            (self._is_date, "date"),
            (self._is_boolean, "boolean"),
        ]

        for test_func, type_name in type_tests:
            if all(test_func(str(v)) for v in clean_values[:min(100, len(clean_values))]):
                return type_name

        return "string"

    def _is_integer(self, value: str) -> bool:
        """Check if value can be converted to integer."""
        try:
            int(value)
            return True
        except (ValueError, TypeError):
            return False

    def _is_float(self, value: str) -> bool:
        """Check if value can be converted to float."""
        try:
            float(value)
            return True
        except (ValueError, TypeError):
            return False

    def _is_date(self, value: str) -> bool:
        """Check if value looks like a date."""
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
            r'\d{2}/\d{2}/\d{4}',  # MM/DD/YYYY
            r'\d{2}-\d{2}-\d{4}',  # MM-DD-YYYY
        ]
        return any(re.match(pattern, value.strip()) for pattern in date_patterns)

    def _is_boolean(self, value: str) -> bool:
        """Check if value is boolean-like."""
        return value.lower().strip() in ['true', 'false', 'yes', 'no', '1', '0']

    def convert_column_type(self, column: str, target_type: str) -> None:
        """Convert a column to the specified type."""
        if column not in self.columns:
            raise ValueError(f"Column '{column}' not found")

        conversion_funcs = {
            "integer": lambda x: int(x) if x and str(x).strip() else None,
            "float": lambda x: float(x) if x and str(x).strip() else None,
            "string": lambda x: str(x) if x is not None else "",
            "boolean": lambda x: str(x).lower().strip() in ['true', 'yes', '1'] if x else False
        }

        if target_type not in conversion_funcs:
            raise ValueError(f"Unsupported type: {target_type}")

        convert_func = conversion_funcs[target_type]
        errors = 0

        for row in self.data:
            try:
                row[column] = convert_func(row.get(column))
            except (ValueError, TypeError):
                row[column] = None
                errors += 1

        if errors > 0:
            print(f"⚠️  {errors} conversion errors in column '{column}'")

    # ============================================================================
    # DATA ANALYSIS AND STATISTICS
    # ============================================================================

    def get_basic_info(self) -> DataSummary:
        """Get basic information about the dataset."""
        if not self.data:
            return DataSummary(0, 0, {}, 0)

        columns_info = {}
        data_types_count = defaultdict(int)

        for col in self.columns:
            values = [row.get(col) for row in self.data]
            non_null_values = [v for v in values if v is not None and str(v).strip()]

            # Detect data type
            data_type = self.detect_data_type([str(v) for v in values])
            data_types_count[data_type] += 1

            # Get unique values count
            unique_values = set(str(v) for v in non_null_values)

            columns_info[col] = ColumnInfo(
                name=col,
                data_type=data_type,
                null_count=len(values) - len(non_null_values),
                unique_count=len(unique_values),
                sample_values=list(unique_values)[:5]  # First 5 unique values
            )

        # Estimate memory usage (rough approximation)
        memory_usage = sys.getsizeof(self.data)

        return DataSummary(
            total_rows=len(self.data),
            total_columns=len(self.columns),
            columns=columns_info,
            memory_usage=memory_usage,
            data_types=dict(data_types_count)
        )

    def calculate_numerical_stats(self, column: str) -> Optional[StatResult]:
        """Calculate statistical measures for a numerical column."""
        if column not in self.columns:
            raise ValueError(f"Column '{column}' not found")

        # Extract and convert numerical values
        values = []
        for row in self.data:
            val = row.get(column)
            if val is not None:
                try:
                    # Try to convert to number
                    if isinstance(val, (int, float)):
                        values.append(float(val))
                    else:
                        values.append(float(str(val)))
                except (ValueError, TypeError):
                    continue

        if not values:
            return None

        try:
            mean_val = statistics.mean(values)
            median_val = statistics.median(values)

            # Mode (most common value)
            try:
                mode_val = statistics.mode(values)
            except statistics.StatisticsError:
                mode_val = None

            # Standard deviation
            std_dev = statistics.stdev(values) if len(values) > 1 else 0

            return StatResult(
                mean=round(mean_val, 2),
                median=median_val,
                mode=mode_val,
                std_dev=round(std_dev, 2),
                min_val=min(values),
                max_val=max(values)
            )
        except Exception as e:
            print(f"Error calculating stats for {column}: {e}")
            return None

    def get_value_counts(self, column: str, top_n: int = 10) -> Counter:
        """Get value counts for a column."""
        if column not in self.columns:
            raise ValueError(f"Column '{column}' not found")

        values = [str(row.get(column, '')) for row in self.data if row.get(column) is not None]
        return Counter(values).most_common(top_n)

    def get_correlation_matrix(self, columns: Optional[List[str]] = None) -> Dict[str, Dict[str, float]]:
        """Calculate correlation matrix for numerical columns."""
        if columns is None:
            # Find numerical columns
            columns = []
            for col in self.columns:
                col_type = self.detect_data_type([str(row.get(col, '')) for row in self.data])
                if col_type in ['integer', 'float']:
                    columns.append(col)

        if len(columns) < 2:
            return {}

        # Extract numerical data
        numerical_data = {}
        for col in columns:
            values = []
            for row in self.data:
                val = row.get(col)
                try:
                    values.append(float(val) if val is not None else 0)
                except (ValueError, TypeError):
                    values.append(0)
            numerical_data[col] = values

        # Calculate correlations
        correlation_matrix = {}
        for col1 in columns:
            correlation_matrix[col1] = {}
            for col2 in columns:
                if col1 == col2:
                    correlation_matrix[col1][col2] = 1.0
                else:
                    try:
                        corr = self._calculate_correlation(numerical_data[col1], numerical_data[col2])
                        correlation_matrix[col1][col2] = round(corr, 3)
                    except:
                        correlation_matrix[col1][col2] = 0.0

        return correlation_matrix

    def _calculate_correlation(self, x: List[float], y: List[float]) -> float:
        """Calculate Pearson correlation coefficient."""
        if len(x) != len(y) or len(x) < 2:
            return 0.0

        mean_x = statistics.mean(x)
        mean_y = statistics.mean(y)

        numerator = sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(len(x)))
        sum_sq_x = sum((x[i] - mean_x) ** 2 for i in range(len(x)))
        sum_sq_y = sum((y[i] - mean_y) ** 2 for i in range(len(y)))

        denominator = (sum_sq_x * sum_sq_y) ** 0.5

        return numerator / denominator if denominator != 0 else 0.0

    # ============================================================================
    # DATA FILTERING AND TRANSFORMATION
    # ============================================================================

    def filter_data(self, conditions: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Filter data based on conditions."""
        filtered_data = []

        for row in self.data:
            matches = True
            for column, condition in conditions.items():
                if column not in row:
                    matches = False
                    break

                value = row[column]

                if isinstance(condition, dict):
                    # Handle operators like {'gt': 30, 'lt': 60}
                    for op, target in condition.items():
                        if not self._apply_operator(value, op, target):
                            matches = False
                            break
                else:
                    # Direct equality check
                    if str(value) != str(condition):
                        matches = False
                        break

            if matches:
                filtered_data.append(row)

        return filtered_data

    def _apply_operator(self, value: Any, operator: str, target: Any) -> bool:
        """Apply comparison operator."""
        try:
            if operator == 'eq':
                return value == target
            elif operator == 'gt':
                return float(value) > float(target)
            elif operator == 'lt':
                return float(value) < float(target)
            elif operator == 'gte':
                return float(value) >= float(target)
            elif operator == 'lte':
                return float(value) <= float(target)
            elif operator == 'contains':
                return str(target).lower() in str(value).lower()
            elif operator == 'startswith':
                return str(value).startswith(str(target))
            elif operator == 'endswith':
                return str(value).endswith(str(target))
        except (ValueError, TypeError):
            return False

        return False

    def group_by(self, column: str, aggregations: Dict[str, str]) -> List[Dict[str, Any]]:
        """Group data by column and apply aggregations."""
        if column not in self.columns:
            raise ValueError(f"Column '{column}' not found")

        grouped = defaultdict(list)
        for row in self.data:
            key = row.get(column)
            grouped[key].append(row)

        results = []
        for group_key, group_rows in grouped.items():
            result = {column: group_key}

            for agg_column, agg_func in aggregations.items():
                if agg_column not in self.columns:
                    continue

                values = [row.get(agg_column) for row in group_rows if row.get(agg_column) is not None]

                if agg_func == 'count':
                    result[f"{agg_column}_count"] = len(values)
                elif agg_func == 'sum':
                    try:
                        numeric_values = [float(v) for v in values]
                        result[f"{agg_column}_sum"] = sum(numeric_values)
                    except (ValueError, TypeError):
                        result[f"{agg_column}_sum"] = 0
                elif agg_func == 'avg':
                    try:
                        numeric_values = [float(v) for v in values]
                        result[f"{agg_column}_avg"] = round(statistics.mean(numeric_values), 2) if numeric_values else 0
                    except (ValueError, TypeError):
                        result[f"{agg_column}_avg"] = 0
                elif agg_func == 'min':
                    try:
                        numeric_values = [float(v) for v in values]
                        result[f"{agg_column}_min"] = min(numeric_values) if numeric_values else None
                    except (ValueError, TypeError):
                        result[f"{agg_column}_min"] = min(values) if values else None
                elif agg_func == 'max':
                    try:
                        numeric_values = [float(v) for v in values]
                        result[f"{agg_column}_max"] = max(numeric_values) if numeric_values else None
                    except (ValueError, TypeError):
                        result[f"{agg_column}_max"] = max(values) if values else None

            results.append(result)

        return results

    # ============================================================================
    # DATA VISUALIZATION (TEXT-BASED)
    # ============================================================================

    def create_histogram(self, column: str, bins: int = 10) -> str:
        """Create a text-based histogram."""
        stats = self.calculate_numerical_stats(column)
        if not stats:
            return f"Cannot create histogram for non-numerical column: {column}"

        # Get numerical values
        values = []
        for row in self.data:
            val = row.get(column)
            if val is not None:
                try:
                    values.append(float(val))
                except (ValueError, TypeError):
                    continue

        if not values:
            return "No valid numerical data found"

        # Create bins
        min_val, max_val = min(values), max(values)
        bin_width = (max_val - min_val) / bins
        bin_counts = [0] * bins

        for value in values:
            bin_index = min(int((value - min_val) / bin_width), bins - 1)
            bin_counts[bin_index] += 1

        # Create text histogram
        max_count = max(bin_counts) if bin_counts else 1
        lines = [f"Histogram for {column}:"]
        lines.append("=" * 50)

        for i, count in enumerate(bin_counts):
            bin_start = min_val + i * bin_width
            bin_end = min_val + (i + 1) * bin_width
            bar_length = int((count / max_count) * 40)
            bar = "█" * bar_length

            lines.append(f"{bin_start:6.1f}-{bin_end:6.1f} │{bar} ({count})")

        lines.append(f"\nStats: Mean={stats.mean}, Median={stats.median}, Std={stats.std_dev}")
        return "\n".join(lines)

    def create_bar_chart(self, column: str, top_n: int = 10) -> str:
        """Create a text-based bar chart."""
        value_counts = self.get_value_counts(column, top_n)

        if not value_counts:
            return f"No data found for column: {column}"

        max_count = value_counts[0][1] if value_counts else 1
        lines = [f"Bar Chart for {column} (Top {top_n}):"]
        lines.append("=" * 50)

        for value, count in value_counts:
            bar_length = int((count / max_count) * 40)
            bar = "█" * bar_length
            value_str = str(value)[:20]  # Truncate long values
            lines.append(f"{value_str:20} │{bar} ({count})")

        return "\n".join(lines)

    # ============================================================================
    # DATA EXPORT
    # ============================================================================

    def export_to_csv(self, filename: str, data: Optional[List[Dict[str, Any]]] = None) -> None:
        """Export data to CSV file."""
        export_data = data or self.data
        if not export_data:
            raise ValueError("No data to export")

        with open(filename, 'w', newline='', encoding='utf-8') as f:
            if export_data:
                writer = csv.DictWriter(f, fieldnames=export_data[0].keys())
                writer.writeheader()
                writer.writerows(export_data)

        print(f"✓ Exported {len(export_data)} rows to {filename}")

    def export_to_json(self, filename: str, data: Optional[List[Dict[str, Any]]] = None) -> None:
        """Export data to JSON file."""
        export_data = data or self.data

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, default=str)

        print(f"✓ Exported {len(export_data)} rows to {filename}")

    def export_summary_report(self, filename: str) -> None:
        """Export a comprehensive summary report."""
        summary = self.get_basic_info()

        report = {
            "dataset_info": {
                "filename": self.filename,
                "total_rows": summary.total_rows,
                "total_columns": summary.total_columns,
                "data_types": summary.data_types,
                "memory_usage_bytes": summary.memory_usage
            },
            "columns": {},
            "numerical_stats": {},
            "generated_at": datetime.now().isoformat()
        }

        # Add column information
        for col_name, col_info in summary.columns.items():
            report["columns"][col_name] = {
                "data_type": col_info.data_type,
                "null_count": col_info.null_count,
                "unique_count": col_info.unique_count,
                "sample_values": col_info.sample_values
            }

            # Add numerical statistics if applicable
            if col_info.data_type in ['integer', 'float']:
                stats = self.calculate_numerical_stats(col_name)
                if stats:
                    report["numerical_stats"][col_name] = {
                        "mean": stats.mean,
                        "median": stats.median,
                        "mode": stats.mode,
                        "std_dev": stats.std_dev,
                        "min": stats.min_val,
                        "max": stats.max_val
                    }

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)

        print(f"✓ Summary report exported to {filename}")

# ============================================================================
# COMMAND LINE INTERFACE
# ============================================================================

def main():
    """Main function with command line interface."""
    parser = argparse.ArgumentParser(description="Data Analyzer Tool")
    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Load command
    load_parser = subparsers.add_parser('load', help='Load data from file')
    load_parser.add_argument('file', help='Data file to load (CSV or JSON)')
    load_parser.add_argument('--delimiter', default=',', help='CSV delimiter (default: ,)')
    load_parser.add_argument('--encoding', default='utf-8', help='File encoding (default: utf-8)')

    # Info command
    info_parser = subparsers.add_parser('info', help='Show dataset information')
    info_parser.add_argument('file', help='Data file')

    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show statistics for a column')
    stats_parser.add_argument('file', help='Data file')
    stats_parser.add_argument('column', help='Column name')

    # Filter command
    filter_parser = subparsers.add_parser('filter', help='Filter data')
    filter_parser.add_argument('file', help='Data file')
    filter_parser.add_argument('--output', help='Output file for filtered data')
    filter_parser.add_argument('conditions', help='Filter conditions as JSON')

    # Visualize command
    viz_parser = subparsers.add_parser('visualize', help='Create text-based visualizations')
    viz_parser.add_argument('file', help='Data file')
    viz_parser.add_argument('column', help='Column name')
    viz_parser.add_argument('--type', choices=['histogram', 'bar'], default='bar', help='Chart type')

    # Demo command
    demo_parser = subparsers.add_parser('demo', help='Run demonstration with sample data')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    analyzer = DataAnalyzer()

    try:
        if args.command == 'demo':
            # Run demonstration
            print("📊 Data Analyzer Demo")
            print("=" * 50)

            analyzer.create_sample_data()

            # Show basic info
            print("\n📋 Dataset Information:")
            summary = analyzer.get_basic_info()
            print(f"Rows: {summary.total_rows}")
            print(f"Columns: {summary.total_columns}")
            print(f"Data types: {summary.data_types}")

            # Show column details
            print(f"\n📊 Column Details:")
            for col_name, col_info in summary.columns.items():
                print(f"  {col_name}: {col_info.data_type} ({col_info.null_count} nulls, {col_info.unique_count} unique)")

            # Show numerical statistics
            print(f"\n🔢 Numerical Statistics:")
            for col in ['age', 'salary']:
                stats = analyzer.calculate_numerical_stats(col)
                if stats:
                    print(f"  {col}: mean={stats.mean}, median={stats.median}, std={stats.std_dev}")

            # Show value counts
            print(f"\n📈 Department Distribution:")
            dept_counts = analyzer.get_value_counts('department')
            for dept, count in dept_counts:
                print(f"  {dept}: {count}")

            # Show visualization
            print(f"\n📊 Salary Distribution:")
            histogram = analyzer.create_histogram('salary')
            print(histogram)

            # Show grouping
            print(f"\n👥 Group Analysis:")
            grouped = analyzer.group_by('department', {'salary': 'avg', 'age': 'avg'})
            for group in grouped:
                print(f"  {group['department']}: avg_salary={group.get('salary_avg', 0)}, avg_age={group.get('age_avg', 0)}")

            # Show correlation
            print(f"\n🔗 Correlation Matrix:")
            correlations = analyzer.get_correlation_matrix(['age', 'salary'])
            for col1, corr_row in correlations.items():
                for col2, corr_val in corr_row.items():
                    if col1 != col2:
                        print(f"  {col1} vs {col2}: {corr_val}")

            return

        # Load data for other commands
        if args.command in ['info', 'stats', 'filter', 'visualize']:
            file_path = Path(args.file)
            if file_path.suffix.lower() == '.json':
                analyzer.load_json(args.file)
            else:
                delimiter = getattr(args, 'delimiter', ',')
                encoding = getattr(args, 'encoding', 'utf-8')
                analyzer.load_csv(args.file, delimiter, encoding)

        if args.command == 'info':
            summary = analyzer.get_basic_info()
            print(f"\nDataset Information:")
            print(f"  File: {args.file}")
            print(f"  Rows: {summary.total_rows}")
            print(f"  Columns: {summary.total_columns}")
            print(f"  Memory usage: {summary.memory_usage / 1024:.1f} KB")
            print(f"  Data types: {summary.data_types}")

            print(f"\nColumn Details:")
            for col_name, col_info in summary.columns.items():
                print(f"  {col_name}:")
                print(f"    Type: {col_info.data_type}")
                print(f"    Null values: {col_info.null_count}")
                print(f"    Unique values: {col_info.unique_count}")
                if col_info.sample_values:
                    print(f"    Sample values: {', '.join(map(str, col_info.sample_values[:3]))}")

        elif args.command == 'stats':
            stats = analyzer.calculate_numerical_stats(args.column)
            if stats:
                print(f"\nStatistics for '{args.column}':")
                print(f"  Mean: {stats.mean}")
                print(f"  Median: {stats.median}")
                print(f"  Mode: {stats.mode}")
                print(f"  Standard Deviation: {stats.std_dev}")
                print(f"  Min: {stats.min_val}")
                print(f"  Max: {stats.max_val}")
            else:
                print(f"Cannot calculate numerical statistics for column: {args.column}")

        elif args.command == 'filter':
            conditions = json.loads(args.conditions)
            filtered = analyzer.filter_data(conditions)
            print(f"Filtered {len(filtered)} rows from {len(analyzer.data)} total rows")

            if args.output:
                if args.output.endswith('.json'):
                    analyzer.export_to_json(args.output, filtered)
                else:
                    analyzer.export_to_csv(args.output, filtered)

        elif args.command == 'visualize':
            if args.type == 'histogram':
                chart = analyzer.create_histogram(args.column)
            else:
                chart = analyzer.create_bar_chart(args.column)
            print(chart)

    except Exception as e:
        print(f"Error: {e}")
        return 1

if __name__ == "__main__":
    main()