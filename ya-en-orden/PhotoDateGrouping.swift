import Foundation

/// Etiquetas estables e independientes del idioma para los álbumes creados por MANU Pocket.
/// La hora se interpreta con la zona horaria que el usuario tiene seleccionada al planificar.
public enum PhotoDateGranularity: String, Codable, CaseIterable, Identifiable, Sendable {
    case month
    case day
    case sixHours
    case hour
    case events

    public var id: String { rawValue }

    public var spanishLabel: String {
        switch self {
        case .month: "Por meses"
        case .day: "Por días"
        case .sixHours: "Cada 6 horas"
        case .hour: "Por horas"
        case .events: "Eventos sugeridos"
        }
    }
}

public enum PhotoDateGroupingPlanner {
    public static let prefix = PocketAlbumNaming.currentPrefix
    public static let legacyPrefix = PocketAlbumNaming.legacyPrefix

    public static func albumTitle(for date: Date,
                                  granularity: PhotoDateGranularity,
                                  calendar: Calendar = .current) -> String {
        let c = calendar.dateComponents([.year, .month, .day, .hour], from: date)
        let y = c.year ?? 0
        let m = c.month ?? 0
        let day = c.day ?? 0
        let yyyyMM = String(format: "%04d-%02d", y, m)
        switch granularity {
        case .month:
            return prefix + yyyyMM
        case .day:
            return prefix + yyyyMM + String(format: "-%02d", day)
        case .sixHours:
            let h = (c.hour ?? 0) / 6 * 6
            return prefix + yyyyMM + String(format: "-%02d · %02d-%02dh", day, h, h + 6)
        case .hour:
            return prefix + yyyyMM + String(format: "-%02d · %02dh", day, c.hour ?? 0)
        case .events:
            // Event album titles depend on the WHOLE group, not one date.
            // Callers must use PhotoEventGroupingPlanner to compute stable titles.
            return prefix + "Evento sin agrupar"
        }
    }

    public static func hasMatchingDate(_ date: Date, albumTitle: String,
                                       granularity: PhotoDateGranularity,
                                       calendar: Calendar = .current) -> Bool {
        guard granularity != .events else { return false }
        return PocketAlbumNaming.equivalentTitles(
            for: Self.albumTitle(for: date, granularity: granularity, calendar: calendar)
        ).contains(albumTitle)
    }
}


/// Compatible album titles when an installed app changes its visible brand.
/// Never renames or deletes PhotoKit albums. Titles outside our three known
/// families are deliberately not aliased.
public enum PocketAlbumNaming {
    public static let currentPrefix = "Ya en Orden · "
    public static let legacyPrefix = "MANU Pocket · "
    public static let currentAIPrefix = "Ya en Orden IA · "
    public static let legacyAIPrefix = "MANU Pocket IA · "
    public static let currentPeoplePrefix = "Ya en Orden · Personas · "
    public static let legacyPeoplePrefix = "MANU Pocket · Personas · "

    /// Preferred title first, legacy alias second; exact names only.
    /// Generic prefix is matched last, after the more specific people family.
    public static func equivalentTitles(for preferred: String) -> [String] {
        let families = [
            (currentAIPrefix, legacyAIPrefix),
            (currentPeoplePrefix, legacyPeoplePrefix),
            (currentPrefix, legacyPrefix)
        ]
        for (current, legacy) in families where preferred.hasPrefix(current) {
            let suffix = String(preferred.dropFirst(current.count))
            guard !suffix.isEmpty else { return [preferred] }
            return [preferred, legacy + suffix]
        }
        return [preferred]
    }

    /// Reuse the newly named album when present, otherwise the old album.
    /// A new album is proposed ONLY when neither is found.
    public static func targetTitle(for preferred: String,
                                   existingTitles: Set<String>) -> String {
        equivalentTitles(for: preferred).first(where: existingTitles.contains) ?? preferred
    }

    /// Deduplicate assets across BOTH current and legacy albums when both
    /// happen to exist. No photos or album identifiers leave the device.
    public static func existingAssetIDs(for preferred: String,
                                        in memberships: [String: Set<String>]) -> Set<String> {
        equivalentTitles(for: preferred).reduce(into: Set<String>()) {
            result, title in result.formUnion(memberships[title, default: []])
        }
    }

    /// Duplicate names in PhotoKit are ambiguous: no arbitrary collection
    /// may be selected when applying an explicitly approved album operation.
    public static func conflictingTitles(preferred: [String],
                                         duplicates: Set<String>) -> [String] {
        let candidates = Set(preferred.flatMap { equivalentTitles(for: $0) })
        return duplicates.intersection(candidates).sorted()
    }

    public static func isKnownAlbum(_ title: String) -> Bool {
        [currentPrefix, legacyPrefix, currentAIPrefix, legacyAIPrefix]
            .contains(where: title.hasPrefix)
    }
}
