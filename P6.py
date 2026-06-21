from sqlalchemy import create_engine, String, ForeignKey, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session


engine = create_engine("sqlite:///library.db", echo=True)
print(engine)


class Base(DeclarativeBase):
    pass


class Author(Base):
    __tablename__ = "authors"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)
    birth_year: Mapped[int] = mapped_column()


class Book(Base):
    __tablename__ = "books"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String)
    year: Mapped[int] = mapped_column()
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))


Base.metadata.create_all(engine)

with Session(engine) as session:
    a1 = Author(name="Лев Толстой", birth_year=1828)
    a2 = Author(name="Фёдор Достоевский", birth_year=1821)
    a3 = Author(name="Рэй Брэдбери", birth_year=1920)
    session.add_all([a1, a2, a3])
    session.commit()

    b1 = Book(title="Война и мир", year=1869, author_id=a1.id)
    b2 = Book(title="Анна Каренина", year=1877, author_id=a1.id)
    b3 = Book(title="Преступление и наказание", year=1866, author_id=a2.id)
    b4 = Book(title="451 градус по Фаренгейту", year=1953, author_id=a3.id)
    b5 = Book(title="Марсианские хроники", year=1950, author_id=a3.id)
    session.add_all([b1, b2, b3, b4, b5])
    session.commit()

    print("\n--- Имена всех авторов ---")
    authors = session.scalars(select(Author)).all()
    for a in authors:
        print(a.name)

    print("\n--- Изменение имени автора ---")
    a3.name = "Рэй Дуглас Брэдбери"
    session.commit()
    print(session.get(Author, a3.id).name)

    print("\n--- Удаление книги ---")
    book_to_delete = session.scalars(select(Book).where(Book.title == "Марсианские хроники")).first()
    session.delete(book_to_delete)
    session.commit()

    print("\n--- Все книги, отсортированные по году (от новых к старым) ---")
    books = session.scalars(select(Book).order_by(Book.year.desc())).all()
    for b in books:
        print(b.year, b.title)

    print("\n--- Книги, изданные после 1950 года ---")
    books = session.scalars(select(Book).where(Book.year > 1950)).all()
    for b in books:
        print(b.title, b.year)

    print("\n--- Автор по конкретному имени ---")
    author = session.scalars(select(Author).where(Author.name == "Лев Толстой")).first()
    print(author.name, author.birth_year)

    print("\n--- Количество книг ---")
    count = session.scalar(select(func.count(Book.id)))
    print(count)

    print("\n--- Первые 3 книги в алфавитном порядке ---")
    books = session.scalars(select(Book).order_by(Book.title).limit(3)).all()
    for b in books:
        print(b.title)