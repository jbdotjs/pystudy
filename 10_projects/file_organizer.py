#!/usr/bin/env python3
"""
Project: Smart File Organizer
=============================

A comprehensive file organization tool that demonstrates:
- File system operations with pathlib
- Pattern matching and regular expressions
- Configuration management
- Logging and error handling
- Progress tracking and statistics
- Undo functionality
- Plugin architecture for custom rules
- Command-line interface
"""

import os
import shutil
import json
import logging
import argparse
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Callable, Any
from datetime import datetime
from collections import defaultdict, Counter
import re
import mimetypes
from dataclasses import dataclass, asdict
from abc import ABC, abstractmethod

# ============================================================================
# CONFIGURATION AND DATA STRUCTURES
# ============================================================================

@dataclass
class OrganizationRule:
    """Represents a file organization rule."""
    name: str
    pattern: str
    destination: str
    description: str
    enabled: bool = True

@dataclass
class FileOperation:
    """Represents a file operation for undo functionality."""
    operation_type: str  # 'move', 'copy', 'delete'
    source_path: str
    destination_path: Optional[str]
    timestamp: str
    rule_name: str

@dataclass
class OrganizationStats:
    """Statistics from organization operation."""
    total_files: int = 0
    organized_files: int = 0
    skipped_files: int = 0
    errors: int = 0
    rules_applied: Dict[str, int] = None
    processing_time: float = 0.0

    def __post_init__(self):
        if self.rules_applied is None:
            self.rules_applied = {}

class FileOrganizer:
    """Main file organizer class."""

    def __init__(self, config_file: Optional[str] = None):
        """Initialize the file organizer."""
        self.config_file = config_file or "organizer_config.json"
        self.history_file = "organizer_history.json"
        self.setup_logging()

        # Load configuration
        self.rules: List[OrganizationRule] = []
        self.settings = {
            "dry_run": False,
            "create_directories": True,
            "handle_conflicts": "rename",  # 'rename', 'skip', 'overwrite'
            "file_extensions": {},
            "exclude_patterns": [".DS_Store", "Thumbs.db", "*.tmp"]
        }

        self.load_config()
        self.operation_history: List[FileOperation] = []
        self.load_history()

    def setup_logging(self):
        """Configure logging."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('file_organizer.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def load_config(self):
        """Load configuration from file."""
        try:
            if Path(self.config_file).exists():
                with open(self.config_file, 'r') as f:
                    config_data = json.load(f)

                # Load rules
                self.rules = [
                    OrganizationRule(**rule) for rule in config_data.get('rules', [])
                ]

                # Load settings
                self.settings.update(config_data.get('settings', {}))

                self.logger.info(f"Loaded {len(self.rules)} rules from {self.config_file}")
            else:
                self._create_default_config()
        except Exception as e:
            self.logger.error(f"Error loading config: {e}")
            self._create_default_config()

    def _create_default_config(self):
        """Create default configuration."""
        self.logger.info("Creating default configuration")

        # Default organization rules
        default_rules = [
            OrganizationRule(
                name="Images",
                pattern="*.{jpg,jpeg,png,gif,bmp,tiff,svg}",
                destination="Organized/Images/{year}/{month}",
                description="Organize images by date"
            ),
            OrganizationRule(
                name="Documents",
                pattern="*.{pdf,doc,docx,txt,rtf,odt}",
                destination="Organized/Documents/{extension}",
                description="Organize documents by type"
            ),
            OrganizationRule(
                name="Videos",
                pattern="*.{mp4,avi,mkv,mov,wmv,flv,webm}",
                destination="Organized/Videos/{year}",
                description="Organize videos by year"
            ),
            OrganizationRule(
                name="Audio",
                pattern="*.{mp3,wav,flac,aac,ogg,wma}",
                destination="Organized/Audio/{extension}",
                description="Organize audio files by format"
            ),
            OrganizationRule(
                name="Archives",
                pattern="*.{zip,rar,7z,tar,gz,bz2}",
                destination="Organized/Archives",
                description="Collect all archive files"
            ),
            OrganizationRule(
                name="Code",
                pattern="*.{py,js,html,css,java,cpp,c,php,rb}",
                destination="Organized/Code/{extension}",
                description="Organize code files by language"
            )
        ]

        self.rules = default_rules
        self.save_config()

    def save_config(self):
        """Save configuration to file."""
        try:
            config_data = {
                'rules': [asdict(rule) for rule in self.rules],
                'settings': self.settings
            }

            with open(self.config_file, 'w') as f:
                json.dump(config_data, f, indent=2)

            self.logger.info(f"Configuration saved to {self.config_file}")
        except Exception as e:
            self.logger.error(f"Error saving config: {e}")

    def load_history(self):
        """Load operation history."""
        try:
            if Path(self.history_file).exists():
                with open(self.history_file, 'r') as f:
                    history_data = json.load(f)
                    self.operation_history = [
                        FileOperation(**op) for op in history_data
                    ]
                self.logger.info(f"Loaded {len(self.operation_history)} operations from history")
        except Exception as e:
            self.logger.error(f"Error loading history: {e}")

    def save_history(self):
        """Save operation history."""
        try:
            history_data = [asdict(op) for op in self.operation_history]
            with open(self.history_file, 'w') as f:
                json.dump(history_data, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving history: {e}")

    # ============================================================================
    # PATTERN MATCHING AND RULE EVALUATION
    # ============================================================================

    def matches_pattern(self, file_path: Path, pattern: str) -> bool:
        """Check if file matches the given pattern."""
        try:
            # Handle brace expansion patterns like *.{jpg,png}
            if '{' in pattern and '}' in pattern:
                # Extract extensions from brace pattern
                base_pattern = pattern.split('{')[0]
                extensions_part = pattern.split('{')[1].split('}')[0]
                extensions = [ext.strip() for ext in extensions_part.split(',')]

                for ext in extensions:
                    full_pattern = base_pattern + ext
                    if file_path.match(full_pattern):
                        return True
                return False

            # Regular glob pattern matching
            return file_path.match(pattern)

        except Exception as e:
            self.logger.warning(f"Pattern matching error for {pattern}: {e}")
            return False

    def should_exclude_file(self, file_path: Path) -> bool:
        """Check if file should be excluded based on exclude patterns."""
        for pattern in self.settings.get('exclude_patterns', []):
            if self.matches_pattern(file_path, pattern):
                return True
        return False

    def resolve_destination_path(self, file_path: Path, destination_template: str) -> Path:
        """Resolve destination path with variable substitution."""
        # Get file information
        file_stat = file_path.stat()
        creation_time = datetime.fromtimestamp(file_stat.st_ctime)
        modification_time = datetime.fromtimestamp(file_stat.st_mtime)

        # Available variables for substitution
        variables = {
            'filename': file_path.stem,
            'extension': file_path.suffix[1:].lower(),  # Remove dot
            'year': str(creation_time.year),
            'month': f"{creation_time.month:02d}",
            'day': f"{creation_time.day:02d}",
            'mod_year': str(modification_time.year),
            'mod_month': f"{modification_time.month:02d}",
            'size_mb': str(round(file_stat.st_size / (1024 * 1024), 1)),
            'mimetype': mimetypes.guess_type(str(file_path))[0] or 'unknown'
        }

        # Substitute variables in destination template
        resolved_path = destination_template
        for var, value in variables.items():
            resolved_path = resolved_path.replace(f'{{{var}}}', value)

        return Path(resolved_path) / file_path.name

    def find_matching_rule(self, file_path: Path) -> Optional[OrganizationRule]:
        """Find the first matching rule for a file."""
        for rule in self.rules:
            if rule.enabled and self.matches_pattern(file_path, rule.pattern):
                return rule
        return None

    # ============================================================================
    # FILE OPERATIONS
    # ============================================================================

    def handle_file_conflict(self, destination: Path) -> Path:
        """Handle file conflicts based on settings."""
        if not destination.exists():
            return destination

        conflict_strategy = self.settings.get('handle_conflicts', 'rename')

        if conflict_strategy == 'skip':
            raise FileExistsError(f"File already exists: {destination}")
        elif conflict_strategy == 'overwrite':
            return destination
        elif conflict_strategy == 'rename':
            # Find a unique name
            counter = 1
            base_name = destination.stem
            extension = destination.suffix
            parent = destination.parent

            while destination.exists():
                new_name = f"{base_name}_{counter}{extension}"
                destination = parent / new_name
                counter += 1

            return destination

        return destination

    def move_file(self, source: Path, destination: Path, rule_name: str) -> bool:
        """Move a file to its destination."""
        try:
            # Create destination directory if needed
            if self.settings.get('create_directories', True):
                destination.parent.mkdir(parents=True, exist_ok=True)

            # Handle conflicts
            final_destination = self.handle_file_conflict(destination)

            if self.settings.get('dry_run', False):
                self.logger.info(f"DRY RUN: Would move {source} -> {final_destination}")
                return True

            # Perform the move
            shutil.move(str(source), str(final_destination))

            # Record operation for undo
            operation = FileOperation(
                operation_type='move',
                source_path=str(final_destination),  # Current location
                destination_path=str(source),        # Original location
                timestamp=datetime.now().isoformat(),
                rule_name=rule_name
            )
            self.operation_history.append(operation)

            self.logger.info(f"Moved: {source} -> {final_destination}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to move {source}: {e}")
            return False

    # ============================================================================
    # MAIN ORGANIZATION LOGIC
    # ============================================================================

    def organize_directory(self, directory: Path, recursive: bool = True) -> OrganizationStats:
        """Organize files in a directory."""
        if not directory.exists() or not directory.is_dir():
            raise ValueError(f"Invalid directory: {directory}")

        self.logger.info(f"Organizing directory: {directory}")
        start_time = datetime.now()

        stats = OrganizationStats()

        # Get all files to process
        if recursive:
            files = [f for f in directory.rglob('*') if f.is_file()]
        else:
            files = [f for f in directory.iterdir() if f.is_file()]

        stats.total_files = len(files)
        self.logger.info(f"Found {stats.total_files} files to process")

        # Process each file
        for file_path in files:
            try:
                # Skip excluded files
                if self.should_exclude_file(file_path):
                    stats.skipped_files += 1
                    continue

                # Find matching rule
                rule = self.find_matching_rule(file_path)
                if not rule:
                    stats.skipped_files += 1
                    continue

                # Resolve destination
                destination = self.resolve_destination_path(file_path, rule.destination)

                # Skip if file is already in the correct location
                if file_path.parent == destination.parent:
                    stats.skipped_files += 1
                    continue

                # Move the file
                if self.move_file(file_path, destination, rule.name):
                    stats.organized_files += 1
                    stats.rules_applied[rule.name] = stats.rules_applied.get(rule.name, 0) + 1
                else:
                    stats.errors += 1

            except Exception as e:
                self.logger.error(f"Error processing {file_path}: {e}")
                stats.errors += 1

        # Calculate processing time
        end_time = datetime.now()
        stats.processing_time = (end_time - start_time).total_seconds()

        # Save history
        self.save_history()

        self.logger.info(f"Organization complete: {stats.organized_files} files organized")
        return stats

    def preview_organization(self, directory: Path, recursive: bool = True) -> List[Tuple[Path, Path, str]]:
        """Preview what would happen during organization."""
        old_dry_run = self.settings.get('dry_run', False)
        self.settings['dry_run'] = True

        preview_results = []

        try:
            # Get all files
            if recursive:
                files = [f for f in directory.rglob('*') if f.is_file()]
            else:
                files = [f for f in directory.iterdir() if f.is_file()]

            for file_path in files:
                if self.should_exclude_file(file_path):
                    continue

                rule = self.find_matching_rule(file_path)
                if rule:
                    destination = self.resolve_destination_path(file_path, rule.destination)
                    if file_path.parent != destination.parent:
                        preview_results.append((file_path, destination, rule.name))

        finally:
            self.settings['dry_run'] = old_dry_run

        return preview_results

    # ============================================================================
    # UNDO FUNCTIONALITY
    # ============================================================================

    def undo_last_operation(self) -> bool:
        """Undo the last organization operation."""
        if not self.operation_history:
            self.logger.info("No operations to undo")
            return False

        # Get operations from the last session (group by timestamp day)
        if self.operation_history:
            last_operation = self.operation_history[-1]
            last_date = datetime.fromisoformat(last_operation.timestamp).date()

            # Find all operations from the same day
            operations_to_undo = []
            for op in reversed(self.operation_history):
                op_date = datetime.fromisoformat(op.timestamp).date()
                if op_date == last_date:
                    operations_to_undo.append(op)
                else:
                    break

            self.logger.info(f"Undoing {len(operations_to_undo)} operations")

            success_count = 0
            for operation in operations_to_undo:
                try:
                    if operation.operation_type == 'move':
                        source = Path(operation.source_path)
                        destination = Path(operation.destination_path)

                        if source.exists():
                            # Create destination directory if needed
                            destination.parent.mkdir(parents=True, exist_ok=True)
                            shutil.move(str(source), str(destination))
                            success_count += 1
                            self.logger.info(f"Undone: {source} -> {destination}")
                        else:
                            self.logger.warning(f"Cannot undo: file not found {source}")

                except Exception as e:
                    self.logger.error(f"Failed to undo operation: {e}")

            # Remove undone operations from history
            self.operation_history = self.operation_history[:-len(operations_to_undo)]
            self.save_history()

            self.logger.info(f"Successfully undone {success_count} operations")
            return success_count > 0

        return False

    # ============================================================================
    # RULE MANAGEMENT
    # ============================================================================

    def add_rule(self, rule: OrganizationRule):
        """Add a new organization rule."""
        self.rules.append(rule)
        self.save_config()
        self.logger.info(f"Added rule: {rule.name}")

    def remove_rule(self, rule_name: str) -> bool:
        """Remove a rule by name."""
        original_count = len(self.rules)
        self.rules = [rule for rule in self.rules if rule.name != rule_name]

        if len(self.rules) < original_count:
            self.save_config()
            self.logger.info(f"Removed rule: {rule_name}")
            return True

        return False

    def enable_rule(self, rule_name: str, enabled: bool = True):
        """Enable or disable a rule."""
        for rule in self.rules:
            if rule.name == rule_name:
                rule.enabled = enabled
                self.save_config()
                self.logger.info(f"Rule {rule_name} {'enabled' if enabled else 'disabled'}")
                return True
        return False

    def list_rules(self) -> List[OrganizationRule]:
        """Get list of all rules."""
        return self.rules.copy()

    # ============================================================================
    # STATISTICS AND REPORTING
    # ============================================================================

    def generate_report(self, stats: OrganizationStats) -> str:
        """Generate a formatted report."""
        report = []
        report.append("File Organization Report")
        report.append("=" * 50)
        report.append(f"Total files found: {stats.total_files}")
        report.append(f"Files organized: {stats.organized_files}")
        report.append(f"Files skipped: {stats.skipped_files}")
        report.append(f"Errors: {stats.errors}")
        report.append(f"Processing time: {stats.processing_time:.2f} seconds")

        if stats.rules_applied:
            report.append("\nRules Applied:")
            for rule_name, count in stats.rules_applied.items():
                report.append(f"  {rule_name}: {count} files")

        return "\n".join(report)

    def get_directory_analysis(self, directory: Path) -> Dict[str, Any]:
        """Analyze directory contents."""
        if not directory.exists():
            return {}

        analysis = {
            'total_files': 0,
            'total_size': 0,
            'file_types': Counter(),
            'extensions': Counter(),
            'large_files': [],  # Files > 100MB
            'duplicate_names': defaultdict(list)
        }

        for file_path in directory.rglob('*'):
            if file_path.is_file():
                analysis['total_files'] += 1

                try:
                    size = file_path.stat().st_size
                    analysis['total_size'] += size

                    # Track extensions
                    ext = file_path.suffix.lower()
                    analysis['extensions'][ext] += 1

                    # Track MIME types
                    mime_type = mimetypes.guess_type(str(file_path))[0]
                    if mime_type:
                        analysis['file_types'][mime_type.split('/')[0]] += 1

                    # Track large files (>100MB)
                    if size > 100 * 1024 * 1024:
                        analysis['large_files'].append({
                            'path': str(file_path),
                            'size_mb': round(size / (1024 * 1024), 1)
                        })

                    # Track potential duplicates by name
                    analysis['duplicate_names'][file_path.name].append(str(file_path))

                except OSError:
                    continue

        # Filter out non-duplicate names
        analysis['duplicate_names'] = {
            name: paths for name, paths in analysis['duplicate_names'].items()
            if len(paths) > 1
        }

        return analysis

# ============================================================================
# COMMAND LINE INTERFACE
# ============================================================================

def main():
    """Main function with command line interface."""
    parser = argparse.ArgumentParser(description="Smart File Organizer")
    parser.add_argument("directory", help="Directory to organize")
    parser.add_argument("--config", help="Configuration file path")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without applying them")
    parser.add_argument("--recursive", action="store_true", default=True, help="Process subdirectories")
    parser.add_argument("--preview", action="store_true", help="Show preview of changes")
    parser.add_argument("--undo", action="store_true", help="Undo last organization")
    parser.add_argument("--analyze", action="store_true", help="Analyze directory contents")
    parser.add_argument("--add-rule", nargs=4, metavar=("NAME", "PATTERN", "DESTINATION", "DESCRIPTION"),
                        help="Add a new organization rule")
    parser.add_argument("--list-rules", action="store_true", help="List all rules")

    args = parser.parse_args()

    # Create organizer
    organizer = FileOrganizer(args.config)

    if args.dry_run:
        organizer.settings['dry_run'] = True

    try:
        directory = Path(args.directory)

        if args.undo:
            success = organizer.undo_last_operation()
            print("Undo completed successfully" if success else "Nothing to undo")
            return

        if args.add_rule:
            name, pattern, destination, description = args.add_rule
            rule = OrganizationRule(name, pattern, destination, description)
            organizer.add_rule(rule)
            print(f"Added rule: {name}")
            return

        if args.list_rules:
            rules = organizer.list_rules()
            print(f"\nOrganization Rules ({len(rules)} total):")
            print("-" * 50)
            for rule in rules:
                status = "✓" if rule.enabled else "✗"
                print(f"{status} {rule.name}")
                print(f"    Pattern: {rule.pattern}")
                print(f"    Destination: {rule.destination}")
                print(f"    Description: {rule.description}")
                print()
            return

        if args.analyze:
            print("Analyzing directory...")
            analysis = organizer.get_directory_analysis(directory)

            print(f"\nDirectory Analysis: {directory}")
            print("=" * 50)
            print(f"Total files: {analysis['total_files']}")
            print(f"Total size: {analysis['total_size'] / (1024**3):.2f} GB")

            print(f"\nFile types:")
            for file_type, count in analysis['file_types'].most_common():
                print(f"  {file_type}: {count} files")

            print(f"\nMost common extensions:")
            for ext, count in analysis['extensions'].most_common(10):
                print(f"  {ext or 'no extension'}: {count} files")

            if analysis['large_files']:
                print(f"\nLarge files (>100MB):")
                for file_info in analysis['large_files'][:5]:
                    print(f"  {file_info['path']} ({file_info['size_mb']} MB)")

            if analysis['duplicate_names']:
                print(f"\nPotential duplicates (same name):")
                for name, paths in list(analysis['duplicate_names'].items())[:5]:
                    print(f"  {name}: {len(paths)} files")

            return

        if args.preview:
            print("Generating preview...")
            preview = organizer.preview_organization(directory, args.recursive)

            if preview:
                print(f"\nPreview: {len(preview)} files would be organized")
                print("-" * 50)

                grouped_by_rule = defaultdict(list)
                for source, dest, rule_name in preview:
                    grouped_by_rule[rule_name].append((source, dest))

                for rule_name, moves in grouped_by_rule.items():
                    print(f"\n{rule_name} ({len(moves)} files):")
                    for source, dest in moves[:3]:  # Show first 3
                        print(f"  {source} -> {dest}")
                    if len(moves) > 3:
                        print(f"  ... and {len(moves) - 3} more files")
            else:
                print("No files would be organized")
            return

        # Perform organization
        print(f"Organizing directory: {directory}")
        if args.dry_run:
            print("DRY RUN MODE - No files will be moved")

        stats = organizer.organize_directory(directory, args.recursive)

        # Print report
        report = organizer.generate_report(stats)
        print(f"\n{report}")

    except Exception as e:
        print(f"Error: {e}")
        return 1

if __name__ == "__main__":
    # Demo mode if run directly
    import tempfile

    print("🗂️  Smart File Organizer Demo")
    print("=" * 50)

    # Create a temporary directory with sample files
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        # Create sample files
        sample_files = [
            "vacation_2023.jpg",
            "report.pdf",
            "song.mp3",
            "presentation.pptx",
            "code.py",
            "movie.mp4",
            "archive.zip",
            "data.csv"
        ]

        print("Creating sample files for demo...")
        for filename in sample_files:
            file_path = temp_path / filename
            file_path.write_text(f"Sample content for {filename}")

        # Create organizer and organize
        organizer = FileOrganizer()

        print(f"\nAnalyzing directory: {temp_path}")
        analysis = organizer.get_directory_analysis(temp_path)
        print(f"Found {analysis['total_files']} files")

        print(f"\nPreviewing organization...")
        preview = organizer.preview_organization(temp_path)
        for source, dest, rule in preview[:5]:
            print(f"  {source.name} -> {dest}")

        print(f"\nOrganizing files...")
        stats = organizer.organize_directory(temp_path)

        print(f"\n{organizer.generate_report(stats)}")

        print(f"\nFinal directory structure:")
        for path in sorted(temp_path.rglob("*")):
            if path.is_file():
                rel_path = path.relative_to(temp_path)
                print(f"  {rel_path}")

    print("\n" + "=" * 50)
    print("Demo completed! Run with --help for command line options.")