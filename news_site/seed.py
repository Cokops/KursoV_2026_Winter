from datetime import datetime, timedelta
from app import app
from models import db, User, Category, News, NewsTranslation

with app.app_context():
    db.drop_all()
    db.create_all()

    # Создаем администратора
    admin = User(username="admin")
    admin.set_password("admin123")
    db.session.add(admin)

    # Создаем категории
    cats = [
        Category(slug="events", name_ru="События", name_en="Events", name_de="Veranstaltungen"),
        Category(slug="projects", name_ru="Проекты", name_en="Projects", name_de="Projekte"),
        Category(slug="announcements", name_ru="Объявления", name_en="Announcements", name_de="Ankuendigungen"),
    ]
    db.session.add_all(cats)
    db.session.flush()

    # 15 новостей с картинками
    demo_news = [
        {
            "cat": cats[0], "days_ago": 1, "img": "https://images.unsplash.com/photo-1552664730-d307ca884978?auto=format&fit=crop&w=800&q=80",
            "ru": ("Ежегодная конференция волонтёров", "Более 200 участников собрались в Туле.", "В минувшие выходные прошла ежегодная конференция волонтёров организации. Участники обсудили планы на год, обменялись опытом и наметили новые социальные проекты."),
            "en": ("Annual Volunteers Conference", "More than 200 participants gathered in Tula.", "Last weekend the organization held its annual volunteers conference. Participants discussed plans for the year, shared experience, and outlined new social projects."),
            "de": ("Jaehrliche Freiwilligenkonferenz", "Mehr als 200 Teilnehmer versammelten sich in Tula.", "Am vergangenen Wochenende fand die jaehrliche Freiwilligenkonferenz der Organisation statt. Die Teilnehmer besprachen Plaene fuer das Jahr und tauschten Erfahrungen aus.")
        },
        {
            "cat": cats[1], "days_ago": 3, "img": "https://images.unsplash.com/photo-1542601906990-b4d3fb778b09?auto=format&fit=crop&w=800&q=80",
            "ru": ("Запуск проекта «Экология города»", "Стартовал новый экологический проект.", "Организация запускает масштабный проект по благоустройству городских парков и очистке берегов рек. Присоединиться к акциям могут все желающие."),
            "en": ("Launch of the City Ecology Project", "A new environmental project has started.", "The organization launches a large-scale project to improve city parks and clean up river banks. Everyone is welcome to join the events."),
            "de": ("Start des Projekts Stadtokologie", "Ein neues Umweltprojekt wurde gestartet.", "Die Organisation startet ein gross angelegtes Projekt zur Verbesserung der Stadtparks und zur Reinigung der Flussufer. Alle Interessierten sind willkommen.")
        },
        {
            "cat": cats[2], "days_ago": 5, "img": "https://images.unsplash.com/photo-1582213782179-e0d53f98f2ca?auto=format&fit=crop&w=800&q=80",
            "ru": ("Объявление о наборе волонтёров", "Открыт набор волонтёров на осенний сезон.", "Приглашаем неравнодушных людей принять участие в осенних мероприятиях. Требуются помощники для работы с детьми и пожилыми людьми. Заявки принимаются до конца месяца."),
            "en": ("Volunteer Recruitment Announcement", "Volunteer recruitment for the autumn season is open.", "We invite caring people to take part in autumn events. Assistants are needed to work with children and the elderly. Applications are accepted until the end of the month."),
            "de": ("Ankuendigung der Freiwilligenrekrutierung", "Die Rekrutierung von Freiwilligen fuer die Herbstsaison ist eroeffnet.", "Wir laden mitfuehlende Menschen ein, an Herbstveranstaltungen teilzunehmen. Assistenten fuer die Arbeit mit Kindern und aelteren Menschen werden benoetigt.")
        },
        {
            "cat": cats[0], "days_ago": 8, "img": "https://images.unsplash.com/photo-1511632765486-a01980e01a18?auto=format&fit=crop&w=800&q=80",
            "ru": ("Благотворительный забег", "Собрано 500 000 рублей на лечение детей.", "В минувшую субботу прошел благотворительный забег. Все собранные средства будут направлены в детский фонд на оплату дорогостоящих операций."),
            "en": ("Charity Run", "500,000 rubles raised for children's treatment.", "Last Saturday a charity run took place. All collected funds will be sent to a children's fund to pay for expensive surgeries."),
            "de": ("Wohltatigkeitslauf", "500.000 Rubel fuer die Behandlung von Kindern gesammelt.", "Am vergangenen Samstag fand ein Wohltatigkeitslauf statt. Alle gesammelten Mittel werden an einen Kinderfonds zur Bezahlung teurer Operationen ueberwiesen.")
        },
        {
            "cat": cats[1], "days_ago": 10, "img": "https://images.unsplash.com/photo-1503676260728-1c00da094a0b?auto=format&fit=crop&w=800&q=80",
            "ru": ("Открытие образовательного центра", "Новый центр для школьников начал работу.", "В нашем городе открылся бесплатный образовательный центр. Волонтеры будут помогать школьникам с математикой и программированием."),
            "en": ("Opening of an Educational Center", "A new center for schoolchildren has started working.", "A free educational center has opened in our city. Volunteers will help schoolchildren with mathematics and programming."),
            "de": ("Eroeffnung eines Bildungszentrums", "Ein neues Zentrum fuer Schulkinder hat seine Arbeit aufgenommen.", "In unserer Stadt wurde ein kostenloses Bildungszentrum eroeffnet. Freiwillige werden Schulkindern in Mathematik und Programmierung helfen.")
        },
        {
            "cat": cats[0], "days_ago": 12, "img": "https://images.unsplash.com/photo-1517048676732-d65bc937f952?auto=format&fit=crop&w=800&q=80",
            "ru": ("Встреча с экспертами", "Прошел мастер-класс по социальному проектированию.", "Приглашенные эксперты рассказали активистам о том, как правильно писать гранты и реализовывать общественные инициативы."),
            "en": ("Meeting with Experts", "A master class on social design was held.", "Invited experts told activists about how to write grants correctly and implement public initiatives."),
            "de": ("Treffen mit Experten", "Ein Meisterkurs zum Thema soziales Design fand statt.", "Eingeladene Experten erklaerten Aktivisten, wie man Stipendien richtig schreibt und oeffentliche Initiativen umsetzt.")
        },
        {
            "cat": cats[2], "days_ago": 15, "img": "https://images.unsplash.com/photo-1559027615-cd4628902d4a?auto=format&fit=crop&w=800&q=80",
            "ru": ("Помощь приютам для животных", "Стартовала акция по сбору корма.", "Волонтеры организации запустили сбор корма и медикаментов для городских приютов бездомных животных. Пункты приема открыты в нескольких районах."),
            "en": ("Helping Animal Shelters", "A food collection campaign has started.", "Organization volunteers launched a collection of food and medicine for city stray animal shelters. Collection points are open in several districts."),
            "de": ("Hilfe fuer Tierheime", "Eine Kampagne zur Sammlung von Tierfutter hat begonnen.", "Freiwillige der Organisation starteten eine Sammlung von Futter und Medikamenten fuer staedtische Tierheime. Sammelstellen sind in mehreren Bezirken geoeffnet.")
        },
        {
            "cat": cats[1], "days_ago": 18, "img": "https://images.unsplash.com/photo-1528605248644-14dd04022da1?auto=format&fit=crop&w=800&q=80",
            "ru": ("Субботник в центральном парке", "Приглашаем на уборку территории.", "В эту субботу состоится общегородской субботник. Организация предоставит весь необходимый инвентарь: перчатки, мешки и грабли."),
            "en": ("Community Cleanup in the Central Park", "We invite you to clean up the area.", "This Saturday a citywide community cleanup will take place. The organization will provide all necessary tools: gloves, bags, and rakes."),
            "de": ("Gemeinschaftsarbeit im Zentralpark", "Wir laden zur Reinigung des Gebiets ein.", "Diesen Samstag findet eine stadtweite Gemeinschaftsarbeit statt. Die Organisation stellt alle notwendigen Werkzeuge zur Verfuegung: Handschuhe, Saecke und Rechen.")
        },
        {
            "cat": cats[0], "days_ago": 22, "img": "https://images.unsplash.com/photo-1524178232363-1fb2b075b655?auto=format&fit=crop&w=800&q=80",
            "ru": ("Лекция о здоровом образе жизни", "Врачи рассказали о профилактике заболеваний.", "В рамках проекта «Здоровое поколение» прошла открытая лекция. Специалисты ответили на вопросы жителей о правильном питании и спорте."),
            "en": ("Lecture on a Healthy Lifestyle", "Doctors talked about disease prevention.", "As part of the Healthy Generation project, an open lecture was held. Specialists answered residents' questions about proper nutrition and sports."),
            "de": ("Vortrag ueber gesunde Lebensweise", "Aerzte sprachen ueber Krankheitspraevention.", "Im Rahmen des Projekts Gesunde Generation fand ein offener Vortrag statt. Spezialisten beantworteten Fragen der Bewohner zu Ernaehrung und Sport.")
        },
        {
            "cat": cats[1], "days_ago": 25, "img": "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?auto=format&fit=crop&w=800&q=80",
            "ru": ("Тренинг для волонтеров", "Обучение основам первой помощи.", "Все желающие смогли пройти бесплатный курс по оказанию первой медицинской помощи. По окончании курса выдаются сертификаты."),
            "en": ("Training for Volunteers", "Learning the basics of first aid.", "Everyone could take a free course on first aid. Certificates are issued at the end of the course."),
            "de": ("Schulung fuer Freiwillige", "Erlernen der Grundlagen der Ersten Hilfe.", "Alle Interessierten konnten einen kostenlosen Erste-Hilfe-Kurs besuchen. Am Ende des Kurses werden Zertifikate ausgestellt.")
        },
        {
            "cat": cats[2], "days_ago": 28, "img": "https://images.unsplash.com/photo-1488521787991-ed7bbaae773c?auto=format&fit=crop&w=800&q=80",
            "ru": ("Сбор книг для сельских библиотек", "Поможем обновить фонды библиотек.", "Запущена акция по сбору художественной и учебной литературы для библиотек в отдаленных селах. Книги можно приносить в главный офис организации."),
            "en": ("Collecting Books for Rural Libraries", "Let's help update library funds.", "A campaign has been launched to collect fiction and educational literature for libraries in remote villages. Books can be brought to the organization's main office."),
            "de": ("Buechersammlung fuer Doerfbibliotheken", "Helfen wir, die Bibliotheksbestaende zu aktualisieren.", "Es wurde eine Kampagne zur Sammlung von Belletristik und Lehrliteratur fuer Bibliotheken in abgelegenen Doerfern gestartet. Buecher koennen ins Hauptbuero gebracht werden.")
        },
        {
            "cat": cats[0], "days_ago": 32, "img": "https://images.unsplash.com/photo-1531482615713-2afd69097998?auto=format&fit=crop&w=800&q=80",
            "ru": ("Экскурсия для пожилых людей", "Организована поездка в исторический музей.", "Волонтеры организовали бесплатную экскурсию для подопечных социального центра. Пожилые люди смогли узнать много нового об истории родного края."),
            "en": ("Excursion for the Elderly", "A trip to the historical museum was organized.", "Volunteers organized a free excursion for the wards of the social center. The elderly were able to learn a lot of new things about the history of their native land."),
            "de": ("Ausflug fuer aeltere Menschen", "Eine Reise zum historischen Museum wurde organisiert.", "Freiwillige organisierten einen kostenlosen Ausflug fuer die Muendel des Sozialzentrums. Aeltere Menschen konnten viel Neues ueber die Geschichte ihrer Heimat erfahren.")
        },
        {
            "cat": cats[1], "days_ago": 35, "img": "https://images.unsplash.com/photo-1556761175-4b46a572b786?auto=format&fit=crop&w=800&q=80",
            "ru": ("Круглый стол с бизнесом", "Обсуждение социального партнерства.", "Представители местного бизнеса и НКО встретились, чтобы обсудить совместные проекты в сфере благотворительности и поддержки незащищенных слоев населения."),
            "en": ("Round Table with Business", "Discussion of social partnership.", "Representatives of local business and NGOs met to discuss joint projects in the field of charity and support for vulnerable groups of the population."),
            "de": ("Runder Tisch mit der Wirtschaft", "Diskussion der sozialen Partnerschaft.", "Vertreter der lokalen Wirtschaft und NRO trafen sich, um gemeinsame Projekte im Bereich Wohltatigkeit und Unterstuetzung gefaehrdeter Bevoelkerungsgruppen zu besprechen.")
        },
        {
            "cat": cats[2], "days_ago": 40, "img": "https://images.unsplash.com/photo-1509099836639-18ba1795216d?auto=format&fit=crop&w=800&q=80",
            "ru": ("Ищем SMM-специалиста", "Требуется помощь в ведении соцсетей.", "Нашей организации требуется волонтер, который сможет помогать с оформлением постов и ведением групп ВКонтакте и Telegram. Опыт приветствуется, но не обязателен."),
            "en": ("Looking for an SMM Specialist", "Help with social media management is needed.", "Our organization needs a volunteer who can help with designing posts and managing VK and Telegram groups. Experience is welcome but not required."),
            "de": ("Wir suchen einen SMM-Spezialisten", "Hilfe bei der Verwaltung sozialer Netzwerke wird benoetigt.", "Unsere Organisation sucht einen Freiwilligen, der bei der Gestaltung von Beitraegen und der Verwaltung von VK- und Telegram-Gruppen helfen kann. Erfahrung ist willkommen, aber nicht erforderlich.")
        },
        {
            "cat": cats[0], "days_ago": 45, "img": "https://images.unsplash.com/photo-1517486808906-6ca8b3f04846?auto=format&fit=crop&w=800&q=80",
            "ru": ("Праздник для детей из детдомов", "Организован новогодний утренник.", "Волонтеры подготовили праздничную программу с конкурсами, подарками и сладкими столами для детей, оставшихся без попечения родителей."),
            "en": ("Holiday for Orphanage Children", "A New Year's matinee was organized.", "Volunteers prepared a festive program with contests, gifts, and sweet tables for children left without parental care."),
            "de": ("Feiertag fuer Waisenhauskinder", "Eine Neujahrsmatinee wurde organisiert.", "Freiwillige bereiteten ein festliches Programm mit Wettbewerben, Geschenken und Suessigkeiten fuer Kinder vor, die ohne elterliche Fuerorge bleiben.")
        }
    ]

    for d in demo_news:
        news = News(
            category_id=d["cat"].id,
            image_url=d["img"],
            published_at=datetime.utcnow() - timedelta(days=d["days_ago"]),
            is_published=True,
        )
        db.session.add(news)
        db.session.flush()
        for lang in ("ru", "en", "de"):
            t, s, b = d[lang]
            db.session.add(NewsTranslation(news_id=news.id, lang=lang, title=t, summary=s, body=b))

    db.session.commit()
    print("База данных успешно заполнена 15 новостями!")
    print("Логин: admin / Пароль: admin123")