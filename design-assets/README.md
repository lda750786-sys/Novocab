# 小说背单词 - 设计资源

## 文件说明

### 1. design-preview.html
设计规范预览文件，可以用浏览器直接打开查看所有组件样式。

### 2. design-system.css
完整的 CSS 设计系统，包含所有 CSS 变量和组件样式。

### 3. design-tokens.json
结构化设计令牌，JSON 格式，方便导入到设计工具。

### 4. figma-design-system.json
Figma 专用设计系统 JSON，可以作为 Figma Plugins 的数据源。

### 5. design-spec.md
完整的文字设计规范文档，包含颜色、字体、间距、圆角、阴影等详细说明。

### 6. icons/
应用图标 SVG 文件：
- `app-icon.svg` - 应用图标
- `icon-novel.svg` - 小说图标

---

## 使用方法

### 在 Figma 中使用

1. **打开 design-preview.html** - 浏览器中查看所有组件
2. **复制颜色值** - 在 Figma 中创建 Color Styles
3. **复制字号等数值** - 在 Figma 中创建 Text Styles
4. **参考组件规范重建** - 根据设计规范在 Figma 中重建组件

### 在代码中使用

```css
/* 引入 CSS 设计系统 */
@import './design-assets/design-system.css';

/* 使用设计变量 */
.my-component {
  background: var(--color-accent);
  border-radius: var(--radius-lg);
  font-size: var(--font-size-body);
}
```

---

## 设计风格

**春日森林 - 温暖自然风格**

- 主色调：森林绿 `#7cb083`
- 强调色：苔藓绿 `#5d6b52`
- 背景色：米白 `#f8faf7`
- 文字色：橄榄绿 `#4a5642`

---

更新时间：2026-05-18