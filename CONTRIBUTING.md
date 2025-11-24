# Contributing to Tile to GeoTIFF Converter

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## 🎯 Ways to Contribute

- **Bug Reports**: Found a bug? Open an issue with details
- **Feature Requests**: Have an idea? Suggest it in discussions
- **Code Contributions**: Pull requests are welcome
- **Documentation**: Improve docs, examples, or README
- **Testing**: Test on different platforms and report results

## 🚀 Getting Started

### Fork and Clone

```bash
# Fork the repository on GitHub, then:
git clone https://github.com/barisariburnu/tile-to-geotiff-converter.git
cd tile-to-geotiff-converter
```

### Development Setup

```bash
#Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dev dependencies
pip install -r requirements-dev.txt
```

## 📝 Code Style

### Python Style Guide

- Follow **PEP 8** conventions
- Use **type hints** where applicable
- Write **docstrings** for functions and classes
- Keep functions focused and under 50 lines when possible

### Example

```python
def calculate_bounds(z: int, x: int, y: int) -> Tuple[float, float, float, float]:
    """
    Calculate EPSG:3857 bounds for a Web Mercator tile.
    
    Args:
        z: Zoom level
        x: Tile X coordinate
        y: Tile Y coordinate
    
    Returns:
        Tuple of (ulx, uly, lrx, lry) in meters
    """
    # Implementation
    pass
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test
python -m pytest tests/test_coordinates.py

# With coverage
python -m pytest --cov=. tests/
```

### Writing Tests

- Place tests in `tests/` directory
- Name test files as `test_*.py`
- Use descriptive test function names

## 📤 Submitting Changes

### Pull Request Process

1. **Create a branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make changes**:
   - Write code
   - Add tests
   - Update documentation

3. **Commit**:
   ```bash
   git add .
   git commit -m "feat: add awesome feature"
   ```

4. **Push**:
   ```bash
   git push origin feature/your-feature-name
   ```

5. **Open Pull Request**:
   - Go to GitHub and open PR
   - Describe your changes
   - Link related issues

### Commit Message Convention

Use conventional commits format:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples**:
```
feat(mosaic): add VRT mosaic generation
fix(coords): correct bounds calculation for tiles
docs(readme): update installation instructions
```

## 🐛 Reporting Bugs

### Bug Report Template

When reporting bugs, include:

```markdown
**Description**: Clear description of the bug

**To Reproduce**:
1. Run command: `python convert-tiles-to-geotiff.py ...`
2. With parameters: ...
3. Error occurs: ...

**Expected Behavior**: What should happen

**Actual Behavior**: What actually happens

**Environment**:
- OS: Windows 11 / Ubuntu 22.04 / macOS 13
- Python version: 3.10.5
- GDAL version: 3.6.2
- Script version: 1.0.0

**Logs/Screenshots**: Attach relevant output
```

## 💡 Feature Requests

### Feature Request Template

```markdown
**Feature**: Brief title

**Problem**: What problem does this solve?

**Proposed Solution**: How should it work?

**Alternatives**: Other approaches considered?

**Additional Context**: Screenshots, examples, etc.
```

## 📚 Documentation

### Documentation Guidelines

- Keep language clear and concise
- Use code examples when applicable
- Update README if adding features
- Document all parameters and return values

## ✅ Code Review Process

### What We Look For

1. **Correctness**: Does it work as intended?
2. **Tests**: Are there adequate tests?
3. **Documentation**: Is it well documented?
4. **Style**: Does it follow conventions?
5. **Performance**: Is it efficient?

### Review Timeline

- Initial review: Within 3-5 days
- Follow-up: Within 2 days of changes

## 🎖️ Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in commit history

## 📞 Questions?

- **GitHub Discussions**: For general questions
- **GitHub Issues**: For bugs and features
- **Email**: maintainer@example.com

## 📜 Code of Conduct

### Our Pledge

We pledge to make participation in our project a harassment-free experience for everyone.

### Our Standards

**Positive behavior**:
- Using welcoming language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what's best for the community

**Unacceptable behavior**:
- Trolling, insulting, or derogatory comments
- Public or private harassment
- Publishing others' private information
- Other unprofessional conduct

## 🙏 Thank You!

Your contributions make this project better for everyone in the GIS community!

---

**Happy Contributing!** 🚀
