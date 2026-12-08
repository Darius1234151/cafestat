import os
import matplotlib
matplotlib.use('Agg')  # Серверде графикалық интерфейссіз сурет салу үшін
import matplotlib.pyplot as plt


def build_all(df, output_dir):
    """
    Pandas DataFrame негізінде 4 түрлі график салып, PNG форматында сақтайды.
    """
    os.makedirs(output_dir, exist_ok=True)
    files = {}

    if df.empty:
        return files

    # 1. Категориялар бойынша сату сомасы (Bar Chart)
    plt.figure(figsize=(6, 4))
    cat_data = df.groupby('category')['total_amount'].sum()
    cat_data.plot(kind='bar', color='#4e73df')
    plt.title('Категориялар бойынша түсім (₸)')
    plt.xlabel('')
    plt.ylabel('Сомасы (₸)')
    plt.tight_layout()
    cat_path = os.path.join(output_dir, 'sales_by_category.png')
    plt.savefig(cat_path)
    plt.close()
    files['sales_by_category'] = 'sales_by_category.png'

    # 2. Төлем түрлерінің үлесі (Pie Chart)
    plt.figure(figsize=(5, 5))
    pay_data = df['payment_method'].value_counts()
    pay_data.plot(kind='pie', autopct='%1.1f%%', startangle=140, colors=['#36b9cc', '#1cc88a', '#f6c23e'])
    plt.title('Төлем түрлерінің үлесі')
    plt.ylabel('')
    plt.tight_layout()
    pay_path = os.path.join(output_dir, 'payment_share.png')
    plt.savefig(pay_path)
    plt.close()
    files['payment_share'] = 'payment_share.png'

    # 3. Күн сайынғы тапсырыстар динамикасы (Line Chart)
    plt.figure(figsize=(6, 4))
    if 'created_at' in df.columns:
        df['date'] = df['created_at'].dt.date
        day_data = df.groupby('date').size()
        day_data.plot(kind='line', marker='o', color='#e74a3b')
    plt.title('Күн сайынғы тапсырыстар саны')
    plt.xlabel('Күн')
    plt.ylabel('Тапсырыс саны')
    plt.tight_layout()
    day_path = os.path.join(output_dir, 'sales_per_day.png')
    plt.savefig(day_path)
    plt.close()
    files['sales_per_day'] = 'sales_per_day.png'

    # 4. ТОП-5 ең өтімді тағамдар (Horizontal Bar Chart)
    plt.figure(figsize=(6, 4))
    top_data = df.groupby('item_name')['quantity'].sum().nlargest(5).sort_values()
    top_data.plot(kind='barh', color='#f6c23e')
    plt.title('Ең өтімді ТОП-5 тағам')
    plt.xlabel('Сатылған саны')
    plt.ylabel('')
    plt.tight_layout()
    top_path = os.path.join(output_dir, 'top_items.png')
    plt.savefig(top_path)
    plt.close()
    files['top_items'] = 'top_items.png'

    return files