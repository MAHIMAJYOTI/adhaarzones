# Next.js Dashboard Setup Instructions

## Quick Start

1. **Navigate to dashboard directory:**
   ```powershell
   cd dashboard
   ```

2. **Install dependencies:**
   ```powershell
   npm install
   ```

3. **Ensure data files are in place:**
   - `public/data/district_stress_statistics.csv` (already copied)
   - `public/data/state_level_insights.csv` (optional, will be generated from districts if missing)

4. **Run development server:**
   ```powershell
   npm run dev
   ```

5. **Open browser:**
   Navigate to `http://localhost:3000`

## Features Implemented

✅ **Modern Next.js 14 App Router**
- Server components and client components
- TypeScript for type safety
- App directory structure

✅ **shadcn/ui Components**
- Card, Select, Tabs components
- Fully accessible with Radix UI primitives
- Customizable with Tailwind CSS

✅ **Interactive Charts (Recharts)**
- Pie charts for stress distribution
- Bar charts for top districts
- Area charts for state trends
- Responsive and interactive

✅ **Framer Motion Animations**
- Smooth page transitions
- Hover effects on cards
- Staggered list animations
- Loading states

✅ **Advanced Features**
- Real-time filtering by state and stress level
- Tabbed interface for different views
- Responsive design (mobile, tablet, desktop)
- Dark mode ready (CSS variables configured)
- Glass morphism effects
- Gradient backgrounds

✅ **Modern UI Elements**
- Stat cards with icons and trends
- Interactive data tables
- Filter controls
- Key insights section
- Recommendations panel

## Project Structure

```
dashboard/
├── app/
│   ├── layout.tsx          # Root layout
│   ├── page.tsx            # Main dashboard page
│   └── globals.css         # Global styles
├── components/
│   └── ui/                 # shadcn/ui components
│       ├── card.tsx
│       ├── select.tsx
│       └── tabs.tsx
├── lib/
│   └── utils.ts            # Utility functions
├── public/
│   └── data/               # CSV data files
└── package.json
```

## Customization

### Colors
Edit `app/globals.css` to change the color scheme. The dashboard uses CSS variables for easy theming.

### Charts
Modify chart configurations in `app/page.tsx`. All charts use Recharts library.

### Components
Add more shadcn/ui components by running:
```bash
npx shadcn-ui@latest add [component-name]
```

## Production Build

```powershell
npm run build
npm start
```

## Troubleshooting

1. **Module not found errors:**
   - Run `npm install` again
   - Delete `node_modules` and `package-lock.json`, then reinstall

2. **CSV data not loading:**
   - Ensure files are in `public/data/` directory
   - Check browser console for CORS errors
   - Verify CSV format is correct

3. **Styling issues:**
   - Ensure Tailwind CSS is properly configured
   - Check `tailwind.config.js` and `postcss.config.js`

## Next Steps

- Add more chart types (scatter plots, heatmaps)
- Implement data export functionality
- Add date range filters
- Create district detail pages
- Add comparison views
- Implement search functionality

